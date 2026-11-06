-- Schéma de la machine de prospection (cahier des charges, section 3).
-- À coller dans l'éditeur SQL de Supabase. Il peut être rejoué sans erreur.
-- Écarts volontaires avec le cahier, testés dans tests/test_schema.py :
--   quota_jour vaut 5 par défaut (planning du palier 2) ; raison_ecart est une liste fermée ;
--   vues en security_invoker et droits retirés à anon et authenticated, pour que rien ne sorte par l'API publique.

create table if not exists campagnes (
  id uuid primary key default gen_random_uuid(),
  nom text not null,
  secteur text not null,
  zone text not null,
  requete_maps text not null,
  offre text not null,              -- une phrase, injectée dans les prompts
  quota_jour int not null default 5,
  active boolean not null default true,
  created_at timestamptz not null default now()
);

create table if not exists prospects (
  id uuid primary key default gen_random_uuid(),
  campagne_id uuid not null references campagnes(id),
  place_id text unique,             -- identifiant Google Maps
  nom_entreprise text not null,
  domaine text unique not null,     -- normalisé, sans www
  site_url text not null,
  telephone text,
  code_postal text,
  ville text,
  siren text,
  dirigeant_prenom text,
  dirigeant_nom text,
  email text,
  statut text not null default 'nouveau' check (statut in (
    'nouveau','identifie','email_ok','scrape','analyse','brouillon',
    'valide','envoye','repondu','ecarte','desinscrit')),
  raison_ecart text,               -- liste fermée : contrainte prospects_raison_ecart_check ci-dessous
  tentatives int not null default 0,
  derniere_erreur text,
  verrou_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists prospects_statut_idx on prospects (statut, updated_at);

-- Date du dernier échec technique (ajout du 21/10) : après n échecs, reserver_lot attend n heures.
alter table prospects add column if not exists echec_at timestamptz;

-- Recréée à chaque passage pour qu'un ajout à la liste atteigne aussi une base existante.
-- doublon_siren (ajout du 21/10) : deux sites du même SIREN, l'entreprise n'est contactée qu'une fois.
-- hors_zone (ajout du 26/10) : code postal hors 77, 93 et 94, écarté par WF-01 et gardé pour ne pas le ressortir.
alter table prospects drop constraint if exists prospects_raison_ecart_check;
alter table prospects add constraint prospects_raison_ecart_check check (raison_ecart in (
  'sans_site','siren_introuvable','entreprise_fermee','dirigeant_personne_morale',
  'email_introuvable','email_non_nominatif','deja_desinscrit','site_inaccessible',
  'contenu_insuffisant','hors_cible','citation_non_verifiee','controle_redaction',
  'rejete_humain','rebond','erreur_technique','doublon_siren','hors_zone'));

create table if not exists analyses (
  prospect_id uuid primary key references prospects(id) on delete cascade,
  markdown_source text not null,
  pertinent boolean,
  activite text,
  opportunite text,
  citation text,
  citation_verifiee boolean not null default false,
  confiance text,
  modele text,
  prompt_version text,
  tokens_entree int,
  tokens_sortie int,
  created_at timestamptz not null default now()
);

create table if not exists messages (
  id uuid primary key default gen_random_uuid(),
  prospect_id uuid unique not null references prospects(id) on delete cascade,
  objet text not null,
  corps text not null,
  prompt_version text,
  decision text not null default 'en_attente'
    check (decision in ('en_attente','valide','rejete')),
  notifie_at timestamptz,
  decide_at timestamptz,
  envoye_at timestamptz,
  reponse_at timestamptz
);

create table if not exists desinscriptions (
  email text primary key,
  domaine text,
  created_at timestamptz not null default now()
);

create table if not exists evenements (
  id bigint generated always as identity primary key,
  prospect_id uuid,
  workflow text not null,
  niveau text not null check (niveau in ('info','alerte','erreur')),
  message text not null,
  detail jsonb,
  created_at timestamptz not null default now()
);

-- updated_at automatique
create or replace function maj_updated_at() returns trigger
language plpgsql set search_path = public as $$
begin new.updated_at = now(); return new; end $$;

drop trigger if exists prospects_updated on prospects;
create trigger prospects_updated before update on prospects
for each row execute function maj_updated_at();

-- réservation atomique d'un lot : skip locked saute les lignes prises par une autre exécution,
-- un verrou de plus de 30 minutes est considéré comme abandonné, un prospect en échec attend 1 h par tentative.
create or replace function reserver_lot(p_statut text, p_taille int)
returns setof prospects language sql set search_path = public as $$
  update prospects set verrou_at = now()
  where id in (
    select id from prospects
    where statut = p_statut
      and tentatives < 3
      and (verrou_at is null or verrou_at < now() - interval '30 minutes')
      and (echec_at is null or echec_at < now() - make_interval(hours => tentatives))
    order by created_at
    limit p_taille
    for update skip locked
  )
  returning *;
$$;

-- échec d'un prospect, appelé par WF-98 : tentative de plus, verrou libéré, mise à l'écart au 3e échec.
-- Un prospect sorti du flux (envoyé, répondu, désinscrit, écarté) n'est pas modifié ; l'erreur est journalisée quand même.
create or replace function echec_prospect(p_prospect uuid, p_workflow text, p_message text)
returns setof prospects language plpgsql set search_path = public as $$
declare
  v_message text := left(coalesce(p_message, 'erreur sans message'), 2000);
  v_ligne prospects;
begin
  update prospects set
    tentatives = tentatives + 1,
    derniere_erreur = v_message,
    echec_at = now(),
    verrou_at = null,
    statut = case when tentatives + 1 >= 3 then 'ecarte' else statut end,
    raison_ecart = case when tentatives + 1 >= 3 then 'erreur_technique' else raison_ecart end
  where id = p_prospect
    and statut not in ('envoye', 'repondu', 'desinscrit', 'ecarte')
  returning * into v_ligne;

  insert into evenements (prospect_id, workflow, niveau, message, detail)
  values (p_prospect, p_workflow, 'erreur', v_message,
          case when v_ligne.id is null then jsonb_build_object('prospect_modifie', false)
               else jsonb_build_object('tentatives', v_ligne.tentatives) end);

  if v_ligne.statut = 'ecarte' then
    insert into evenements (prospect_id, workflow, niveau, message)
    values (p_prospect, p_workflow, 'alerte', 'prospect écarté après 3 échecs techniques');
  end if;

  if v_ligne.id is not null then
    return next v_ligne;
  end if;
end $$;

-- insertion des fiches Google Maps, appelée par WF-01. Aucun doublon : on conflict do nothing sur domaine et place_id.
-- Une fiche sans site est gardée en ecarte / sans_site (domaine fictif sans-site.<place_id>) pour ne pas la ressortir.
create or replace function inserer_fiches(p_campagne uuid, p_fiches jsonb)
returns table (recues int, inserees int, ignorees int, ecartees int)
language plpgsql set search_path = public as $$
declare
  v_recues int := jsonb_array_length(p_fiches);
  v_inserees int;
  v_ecartees int;
begin
  with nouvelles as (
    insert into prospects (campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville,
                           statut, raison_ecart)
    select p_campagne, f.place_id, f.nom_entreprise,
           coalesce(f.domaine, 'sans-site.' || f.place_id), coalesce(f.site_url, ''),
           f.telephone, f.code_postal, f.ville,
           case when f.raison_ecart is null then 'nouveau' else 'ecarte' end, f.raison_ecart
    from jsonb_to_recordset(p_fiches) as f(place_id text, nom_entreprise text, domaine text, site_url text,
                                           telephone text, code_postal text, ville text, raison_ecart text)
    where f.domaine is not null or f.place_id is not null
    on conflict do nothing
    returning statut
  )
  select count(*), count(*) filter (where statut = 'ecarte') into v_inserees, v_ecartees from nouvelles;

  insert into evenements (workflow, niveau, message, detail)
  values ('WF-01', 'info', 'fiches Google Maps traitées',
          jsonb_build_object('recues', v_recues, 'inserees', v_inserees,
                             'ignorees', v_recues - v_inserees, 'ecartees', v_ecartees));

  return query select v_recues, v_inserees, v_recues - v_inserees, v_ecartees;
end $$;

-- résultat de l'identification, appelé par WF-02 pour chaque prospect du lot.
-- Sans raison : identifie (SIREN, prénom et nom obligatoires). Avec raison : ecarte.
-- Un SIREN déjà porté par un prospect encore dans le flux donne ecarte / doublon_siren.
create or replace function enregistrer_identification(p_prospect uuid, p_siren text, p_prenom text, p_nom text,
                                                      p_raison text)
returns text language plpgsql set search_path = public as $$
declare
  v_raison text := p_raison;
  v_statut text;
begin
  if p_siren is not null and p_siren !~ '^[0-9]{9}$' then
    raise exception 'SIREN mal formé : %', p_siren;
  end if;
  if v_raison is null and (p_siren is null or p_prenom is null or p_nom is null) then
    raise exception 'identification incomplète pour le prospect %', p_prospect;
  end if;
  if v_raison is null and exists (
    select 1 from prospects where siren = p_siren and id <> p_prospect and statut <> 'ecarte') then
    v_raison := 'doublon_siren';
  end if;

  update prospects set
    siren = p_siren,
    dirigeant_prenom = case when v_raison is null then p_prenom end,
    dirigeant_nom = case when v_raison is null then p_nom end,
    statut = case when v_raison is null then 'identifie' else 'ecarte' end,
    raison_ecart = v_raison,
    verrou_at = null,
    derniere_erreur = null
  where id = p_prospect and statut = 'nouveau'
  returning statut into v_statut;
  return v_statut;
end $$;

-- résultat de la recherche d'email, appelée par WF-03 pour chaque prospect du lot.
-- Sans raison : email_ok, sauf si l'email, son domaine ou le domaine du prospect est dans desinscriptions
-- (deja_desinscrit). Avec raison : ecarte. L'email n'est gardé que pour email_ok (minimisation).
create or replace function enregistrer_email(p_prospect uuid, p_email text, p_raison text)
returns text language plpgsql set search_path = public as $$
declare
  v_email text := lower(trim(p_email));
  v_raison text := p_raison;
  v_statut text;
begin
  if v_raison is null and v_email is null then
    raise exception 'email absent pour le prospect %', p_prospect;
  end if;
  if v_raison is null and v_email !~ '^[^@\s]+@[^@\s]+\.[^@\s]+$' then
    raise exception 'email mal formé pour le prospect %', p_prospect;
  end if;
  if v_raison is null and exists (
    select 1 from desinscriptions d, prospects p
    where p.id = p_prospect
      and (lower(d.email) = v_email
           or lower(d.domaine) in (split_part(v_email, '@', 2), lower(p.domaine)))) then
    v_raison := 'deja_desinscrit';
  end if;

  update prospects set
    email = case when v_raison is null then v_email end,
    statut = case when v_raison is null then 'email_ok' else 'ecarte' end,
    raison_ecart = v_raison,
    verrou_at = null,
    derniere_erreur = null
  where id = p_prospect and statut = 'identifie'
  returning statut into v_statut;
  return v_statut;
end $$;

-- résultat du scraping, appelé par WF-04 pour chaque prospect du lot.
-- Sans raison : scrape, avec le Markdown assemblé dans analyses (remplacé s'il existe déjà). Avec raison : ecarte,
-- rien n'est gardé.
create or replace function enregistrer_scraping(p_prospect uuid, p_markdown text, p_raison text)
returns text language plpgsql set search_path = public as $$
declare
  v_statut text;
begin
  if p_raison is null and coalesce(trim(p_markdown), '') = '' then
    raise exception 'Markdown absent pour le prospect %', p_prospect;
  end if;
  if p_raison is null and length(p_markdown) > 15000 then
    raise exception 'Markdown de plus de 15 000 caractères pour le prospect %', p_prospect;
  end if;

  update prospects set
    statut = case when p_raison is null then 'scrape' else 'ecarte' end,
    raison_ecart = p_raison,
    verrou_at = null,
    derniere_erreur = null
  where id = p_prospect and statut = 'email_ok'
  returning statut into v_statut;

  if v_statut = 'scrape' then
    insert into analyses (prospect_id, markdown_source) values (p_prospect, p_markdown)
    on conflict (prospect_id) do update set markdown_source = excluded.markdown_source;
  end if;
  return v_statut;
end $$;

-- résultat de l'analyse IA, appelé par WF-05 pour chaque prospect du lot (ajout du 26/10).
-- p_analyse : réponse du modèle vérifiée par le workflow (pertinent, activite, opportunite, citation, confiance,
-- raison_non_pertinent) plus citation_verifiee, modele, prompt_version, tokens_entree, tokens_sortie.
-- Sans raison : analyse, seulement pour un cabinet pertinent, de confiance haute ou moyenne, à citation vérifiée.
-- Avec raison (hors_cible ou citation_non_verifiee) : ecarte. Dans les deux cas l'analyse est gardée dans analyses :
-- elle sert au jeu de test des prompts (cahier, section 5) et ne contient aucune donnée personnelle.
create or replace function enregistrer_analyse(p_prospect uuid, p_analyse jsonb, p_raison text)
returns text language plpgsql set search_path = public as $$
declare
  v_confiance text := p_analyse->>'confiance';
  v_statut text;
begin
  if p_raison is not null and p_raison not in ('hors_cible', 'citation_non_verifiee') then
    raise exception 'raison étrangère à WF-05 : %', p_raison;
  end if;
  if v_confiance is not null and v_confiance not in ('haute', 'moyenne', 'basse') then
    raise exception 'confiance hors liste : %', v_confiance;
  end if;
  if p_raison is null and not (
      coalesce((p_analyse->>'pertinent')::boolean, false)
      and v_confiance in ('haute', 'moyenne')
      and coalesce((p_analyse->>'citation_verifiee')::boolean, false)
      and coalesce(trim(p_analyse->>'citation'), '') <> ''
      and coalesce(trim(p_analyse->>'activite'), '') <> ''
      and coalesce(trim(p_analyse->>'opportunite'), '') <> '') then
    raise exception 'analyse incomplète ou non vérifiée pour le prospect %', p_prospect;
  end if;

  update prospects set
    statut = case when p_raison is null then 'analyse' else 'ecarte' end,
    raison_ecart = p_raison,
    verrou_at = null,
    derniere_erreur = null
  where id = p_prospect and statut = 'scrape'
  returning statut into v_statut;

  if v_statut is not null then
    update analyses set
      pertinent = (p_analyse->>'pertinent')::boolean,
      activite = p_analyse->>'activite',
      opportunite = p_analyse->>'opportunite',
      citation = p_analyse->>'citation',
      citation_verifiee = coalesce((p_analyse->>'citation_verifiee')::boolean, false),
      confiance = v_confiance,
      modele = p_analyse->>'modele',
      prompt_version = p_analyse->>'prompt_version',
      tokens_entree = (p_analyse->>'tokens_entree')::int,
      tokens_sortie = (p_analyse->>'tokens_sortie')::int
    where prospect_id = p_prospect;
  end if;
  return v_statut;
end $$;

-- expéditeur, pour le pied de mail ajouté par WF-06 (ajout du 27/10) : renseigné par Amad, jamais envoyé au modèle.
alter table campagnes add column if not exists expediteur_prenom text;
alter table campagnes add column if not exists expediteur_nom text;
alter table campagnes add column if not exists expediteur_site text;

-- brouillon rédigé par WF-06 pour chaque prospect du lot (ajout du 27/10).
-- p_message : objet, corps (pied de mail compris), modele, prompt_version, tokens_entree, tokens_sortie,
-- controles_rates (liste de textes courts).
-- Sans raison : ligne messages en_attente (un ancien message du prospect est remplacé), statut brouillon.
-- Raison controle_redaction : ecarte, la liste des contrôles ratés dans evenements, sans le texte de l'email.
create or replace function enregistrer_brouillon(p_prospect uuid, p_message jsonb, p_raison text)
returns text language plpgsql set search_path = public as $$
declare
  v_statut text;
begin
  if p_raison is not null and p_raison <> 'controle_redaction' then
    raise exception 'raison étrangère à WF-06 : %', p_raison;
  end if;
  if p_raison is null and (coalesce(trim(p_message->>'objet'), '') = '' or coalesce(trim(p_message->>'corps'), '') = '') then
    raise exception 'brouillon sans objet ou sans corps pour le prospect %', p_prospect;
  end if;

  update prospects set
    statut = case when p_raison is null then 'brouillon' else 'ecarte' end,
    raison_ecart = p_raison,
    verrou_at = null,
    derniere_erreur = null
  where id = p_prospect and statut = 'analyse'
  returning statut into v_statut;

  if v_statut = 'brouillon' then
    insert into messages (prospect_id, objet, corps, prompt_version)
    values (p_prospect, p_message->>'objet', p_message->>'corps', p_message->>'prompt_version')
    on conflict (prospect_id) do update set
      objet = excluded.objet, corps = excluded.corps, prompt_version = excluded.prompt_version,
      decision = 'en_attente', notifie_at = null, decide_at = null, envoye_at = null, reponse_at = null;
  elsif v_statut = 'ecarte' then
    insert into evenements (prospect_id, workflow, niveau, message, detail)
    values (p_prospect, 'WF-06', 'info', 'email écarté après deux essais',
            jsonb_build_object('controles_rates', coalesce(p_message->'controles_rates', '[]'::jsonb)));
  end if;
  return v_statut;
end $$;

-- brouillons à proposer sur Telegram, appelé par WF-07 (ajout du 27/10, plan docs/plans/2026-10-27-wf07-validation.md).
-- Messages en attente d'un prospect « brouillon » (moins de 3 échecs), jamais proposés ou proposés il y a plus de
-- 50 heures sans décision (attente perdue). notifie_at est écrit ici, avant l'envoi. Pas d'email : inutile pour décider.
create or replace function reserver_validation(p_limite int)
returns table (message_id uuid, prospect_id uuid, objet text, corps text, nom_entreprise text, ville text,
               site_url text, dirigeant_prenom text, dirigeant_nom text, citation text)
language sql set search_path = public as $$
  with choisis as (
    select m.id
    from messages m
    join prospects p on p.id = m.prospect_id
    where m.decision = 'en_attente' and p.statut = 'brouillon' and p.tentatives < 3
      and (m.notifie_at is null or m.notifie_at < now() - interval '50 hours')
    order by p.updated_at, m.id
    limit p_limite
    for update of m skip locked
  ), notifies as (
    update messages m set notifie_at = now() from choisis c where m.id = c.id
    returning m.id, m.prospect_id, m.objet, m.corps
  )
  select n.id, n.prospect_id, n.objet, n.corps, p.nom_entreprise, p.ville, p.site_url, p.dirigeant_prenom,
         p.dirigeant_nom, a.citation
  from notifies n
  join prospects p on p.id = n.prospect_id
  left join analyses a on a.prospect_id = n.prospect_id
  order by p.updated_at, n.id;
$$;

-- décision lue sur Telegram par WF-07b (ajout du 27/10) : valide, rejete, expire (48 h sans réponse : le brouillon
-- sera reproposé) ou echec (envoi impossible : une tentative de plus). Seul un message encore en attente est
-- modifié : un second clic ne change rien. Rend le statut du prospect, ou null.
create or replace function enregistrer_decision(p_message uuid, p_decision text, p_detail text)
returns text language plpgsql set search_path = public as $$
declare
  v_prospect uuid;
  v_statut text;
begin
  if p_decision not in ('valide', 'rejete', 'expire', 'echec') then
    raise exception 'décision inconnue : %', p_decision;
  end if;

  if p_decision in ('valide', 'rejete') then
    -- Le prospect est verrouillé, et la décision ignorée s'il n'est plus « brouillon » : un clic sur un vieux
    -- message ne valide pas un prospect désinscrit ou écarté pendant l'attente (relecture du 27/10).
    select p.id into v_prospect
    from messages m join prospects p on p.id = m.prospect_id
    where m.id = p_message and m.decision = 'en_attente' and p.statut = 'brouillon'
    for update of m, p;
    if v_prospect is null then
      return null;
    end if;
    update messages set decision = p_decision, decide_at = now() where id = p_message;
    update prospects set
      statut = case when p_decision = 'valide' then 'valide' else 'ecarte' end,
      raison_ecart = case when p_decision = 'valide' then null else 'rejete_humain' end,
      verrou_at = null,
      derniere_erreur = null
    where id = v_prospect and statut = 'brouillon'
    returning statut into v_statut;
    insert into evenements (prospect_id, workflow, niveau, message)
    values (v_prospect, 'WF-07', 'info',
            case when p_decision = 'valide' then 'brouillon validé sur Telegram' else 'brouillon rejeté sur Telegram' end);
    return v_statut;
  end if;

  update messages set notifie_at = null
  where id = p_message and decision = 'en_attente'
  returning prospect_id into v_prospect;
  if v_prospect is null then
    return null;
  end if;
  if p_decision = 'echec' then
    perform echec_prospect(v_prospect, 'WF-07', coalesce(p_detail, 'envoi Telegram impossible'));
  end if;
  select statut into v_statut from prospects where id = v_prospect;
  return case when v_statut = 'brouillon' then 'en_attente' else v_statut end;
end $$;

-- régénération après un changement de consigne (ajout du 06/11, redaction_v2 : pied de mail RGPD corrigé). Lancée à
-- la main. Seuls les brouillons sans décision, d'une autre version, et sans message Telegram encore en attente
-- (proposé il y a moins de 50 heures) repartent en « analyse » ; WF-06 les réécrit (enregistrer_brouillon remplace
-- le message). Un événement par prospect, sans le texte de l'email. Rend le nombre de prospects remis.
create or replace function remettre_en_redaction(p_version text)
returns int language plpgsql set search_path = public as $$
declare
  v_nb int;
begin
  if coalesce(trim(p_version), '') = '' then
    raise exception 'version de prompt obligatoire';
  end if;
  with choisis as (
    select m.id, m.prospect_id, m.prompt_version
    from messages m join prospects p on p.id = m.prospect_id
    where m.decision = 'en_attente' and p.statut = 'brouillon' and m.prompt_version is distinct from p_version
      and (m.notifie_at is null or m.notifie_at < now() - interval '50 hours')
    for update of m, p
  ), messages_remis as (
    update messages m set notifie_at = null from choisis c where m.id = c.id
  ), remis as (
    update prospects p set statut = 'analyse', verrou_at = null, derniere_erreur = null
    from choisis c where p.id = c.prospect_id
    returning p.id, c.prompt_version
  )
  insert into evenements (prospect_id, workflow, niveau, message, detail)
  select id, 'WF-06', 'info', 'brouillon remis en rédaction',
         jsonb_build_object('ancienne_version', prompt_version, 'nouvelle_version', p_version)
  from remis;
  get diagnostics v_nb = row_count;
  return v_nb;
end $$;

-- avant l'appel Dropcontact (WF-03) : un prospect dont le domaine est dans desinscriptions est écarté en
-- deja_desinscrit, sans que ses données partent chez un tiers. Rend les autres prospects identifiés du lot.
create or replace function filtrer_desinscrits(p_ids text)
returns setof prospects language plpgsql set search_path = public as $$
declare
  v_ids uuid[] := coalesce(string_to_array(nullif(p_ids, ''), ',')::uuid[], '{}');
begin
  with ecartes as (
    update prospects p set statut = 'ecarte', raison_ecart = 'deja_desinscrit', verrou_at = null
    where p.id = any(v_ids) and p.statut = 'identifie'
      and exists (select 1 from desinscriptions d where lower(d.domaine) = lower(p.domaine))
    returning p.id
  )
  insert into evenements (prospect_id, workflow, niveau, message)
  select id, 'WF-03', 'info', 'domaine désinscrit, écarté avant Dropcontact' from ecartes;
  return query select * from prospects where id = any(v_ids) and statut = 'identifie' order by created_at;
end $$;

-- arrêt d'un lot sans faute du prospect (crédits Dropcontact épuisés, WF-03) : verrous levés, aucune tentative
-- comptée, une alerte dans evenements. p_ids : id séparés par des virgules (forme simple à passer depuis n8n).
create or replace function liberer_prospects(p_ids text, p_workflow text, p_message text)
returns int language plpgsql set search_path = public as $$
declare
  v_ids uuid[] := coalesce(string_to_array(nullif(p_ids, ''), ',')::uuid[], '{}');
  v_nb int;
begin
  update prospects set verrou_at = null where id = any(v_ids) and verrou_at is not null;
  get diagnostics v_nb = row_count;
  insert into evenements (workflow, niveau, message, detail)
  values (p_workflow, 'alerte', left(coalesce(p_message, 'lot arrêté'), 2000), jsonb_build_object('prospects', v_nb));
  return v_nb;
end $$;

-- interface de consultation (ajout du 27/10, plan docs/plans/2026-10-27-interface.md) : le rôle interface_lecture
-- ne voit que ces vues, en lecture. Elles appartiennent au propriétaire des tables et lisent donc sous RLS sans
-- politique publique ; le rôle n'a aucun droit sur les tables. Mot de passe et connexion donnés par Amad, hors dépôt :
-- alter role interface_lecture with login password '…';
do $$ begin
  if not exists (select from pg_roles where rolname = 'interface_lecture') then
    create role interface_lecture nologin;
  end if;
end $$;
create schema if not exists interface;

create or replace view interface.campagnes as
  select id, nom, secteur, zone, offre, quota_jour, active, expediteur_prenom, expediteur_nom, expediteur_site,
         created_at
  from campagnes;

create or replace view interface.entreprises as
  select p.id, p.campagne_id, p.nom_entreprise, p.domaine, p.site_url, p.telephone, p.code_postal, p.ville, p.siren,
         p.dirigeant_prenom, p.dirigeant_nom, p.email, p.statut, p.raison_ecart, p.tentatives, p.derniere_erreur,
         p.echec_at, p.verrou_at, p.created_at, p.updated_at,
         coalesce(left(p.code_postal, 2) in ('77', '93', '94'), false) as dans_zone,
         a.pertinent, a.confiance, a.citation_verifiee,
         m.id as message_id, m.decision as message_decision
  from prospects p
  left join analyses a on a.prospect_id = p.id
  left join messages m on m.prospect_id = p.id;

create or replace view interface.analyses as
  select prospect_id, markdown_source, pertinent, activite, opportunite, citation, citation_verifiee, confiance,
         modele, prompt_version, tokens_entree, tokens_sortie, created_at
  from analyses;

create or replace view interface.messages as
  select m.id, m.prospect_id, m.objet, m.corps, m.prompt_version, m.decision, m.notifie_at, m.decide_at,
         m.envoye_at, m.reponse_at,
         p.nom_entreprise, p.ville, p.code_postal, p.site_url, p.dirigeant_prenom, p.dirigeant_nom, p.email,
         p.statut, p.updated_at,
         a.citation, a.activite, a.opportunite, a.confiance
  from messages m
  join prospects p on p.id = m.prospect_id
  left join analyses a on a.prospect_id = m.prospect_id;

create or replace view interface.evenements as
  select e.id, e.prospect_id, e.workflow, e.niveau, e.message, e.detail, e.created_at, p.nom_entreprise
  from evenements e
  left join prospects p on p.id = e.prospect_id;

revoke all on schema interface from public, anon, authenticated;
revoke all on all tables in schema interface from public, anon, authenticated;
grant usage on schema interface to interface_lecture;
grant select on all tables in schema interface to interface_lecture;

-- pilotage
create or replace view v_entonnoir with (security_invoker = true) as
  select statut, count(*) as nb from prospects group by statut;

create or replace view v_ecarts with (security_invoker = true) as
  select raison_ecart, count(*) as nb from prospects
  where statut = 'ecarte' group by raison_ecart order by nb desc;

-- aucune table exposée à l'API publique
alter table campagnes enable row level security;
alter table prospects enable row level security;
alter table analyses enable row level security;
alter table messages enable row level security;
alter table desinscriptions enable row level security;
alter table evenements enable row level security;

revoke all on campagnes, prospects, analyses, messages, desinscriptions, evenements,
  v_entonnoir, v_ecarts from anon, authenticated;
revoke all on function reserver_lot(text, int), maj_updated_at(), echec_prospect(uuid, text, text),
  inserer_fiches(uuid, jsonb), enregistrer_identification(uuid, text, text, text, text),
  enregistrer_email(uuid, text, text), liberer_prospects(text, text, text), filtrer_desinscrits(text),
  enregistrer_scraping(uuid, text, text), enregistrer_analyse(uuid, jsonb, text),
  enregistrer_brouillon(uuid, jsonb, text), reserver_validation(int), enregistrer_decision(uuid, text, text),
  remettre_en_redaction(text)
  from public, anon, authenticated;
