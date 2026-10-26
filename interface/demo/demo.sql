-- Mode démo : données entièrement fictives, générées par scripts/generer_demo.py. Ne pas modifier à la main.
begin;
insert into campagnes (id, nom, secteur, zone, requete_maps, offre, quota_jour, expediteur_prenom, expediteur_nom, expediteur_site) values ('1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'Experts-comptables 77 et est parisien', 'expert-comptable', 'Seine-et-Marne et est parisien', 'expert-comptable', 'Je relie l''outil où naissent les factures de vos clients PME à une plateforme agréée, sans changer leurs habitudes.', 5, 'Alex', 'Durand', 'https://alex-durand.example');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('c368b428-6bdd-493c-a64f-a482a80a08d5', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-1', 'Compta Lagny Dumont', 'compta-lagny-dumont.example', 'https://www.compta-lagny-dumont.example', '01 46 40 29 10', '77400', 'Lagny-sur-Marne', '000000001', 'Nathalie', 'Marchal', 'nathalie.marchal@compta-lagny-dumont.example', 'brouillon', null, 0, null, now() - interval '16 hours', now() - interval '5 hours' - interval '13 minutes');
insert into analyses (prospect_id, markdown_source, pertinent, activite, opportunite, citation, citation_verifiee, confiance, modele, prompt_version, tokens_entree, tokens_sortie) values ('c368b428-6bdd-493c-a64f-a482a80a08d5', '--- PAGE : https://www.compta-lagny-dumont.example/ ---
# Compta Lagny Dumont

Expertise comptable à Lagny-sur-Marne depuis 1994.

## E-commerce

Avec nous, vos ventes Shopify ou WooCommerce sont intégrées automatiquement dans votre comptabilité, et votre TVA intracommunautaire est suivie.

--- PAGE : https://www.compta-lagny-dumont.example/missions ---
## Missions

- Tenue et révision comptable
- Bilans et liasses fiscales
- Paie et social
- Conseil en gestion et prévisionnel', true, 'Cabinet qui suit des e-commerçants et des créateurs de boutiques en ligne.', 'Les ventes passent par Shopify ou WooCommerce, dont les factures devront rejoindre une plateforme agréée.', 'vos ventes Shopify ou WooCommerce sont intégrées automatiquement dans votre comptabilité', true, 'moyenne', 'claude-haiku-5-5', 'analyse_v1', 6619, 598);
insert into messages (prospect_id, objet, corps, prompt_version, decision, decide_at, envoye_at) values ('c368b428-6bdd-493c-a64f-a482a80a08d5', 'vos clients et la facture électronique', 'Bonjour Nathalie,

J''ai lu sur votre site : « Vos ventes Shopify ou WooCommerce sont intégrées automatiquement dans votre comptabilité ». Je suis développeur et je relie l''outil où naissent les factures à une plateforme agréée, sans changer leurs habitudes. Certains de vos clients PME facturent-ils depuis un outil qu''un logiciel de facturation standard ne remplacera pas ? Je peux vous montrer le principe sur un export anonymisé. Le cabinet reste votre conseil sur la partie fiscale. Auriez-vous quinze minutes cette semaine ou la suivante ?

Alex Durand
Développeur, raccordement à la facture électronique
https://alex-durand.example

Vos coordonnées professionnelles proviennent de sources publiques
(fiche Google, annuaire des entreprises, site de votre société).
Pour ne plus recevoir de message de ma part, répondez « stop ».', 'redaction_v1', 'en_attente', null, null);
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('68206191-21ce-4a9a-bb9b-aec10aba002c', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-2', 'Jacquet Gestion', 'jacquet-gestion.example', 'https://www.jacquet-gestion.example', '01 76 85 22 28', '77170', 'Brie-Comte-Robert', '000000002', 'Nathalie', 'Renaud', 'nathalie.renaud@jacquet-gestion.example', 'brouillon', null, 0, null, now() - interval '49 hours', now() - interval '22 hours' - interval '40 minutes');
insert into analyses (prospect_id, markdown_source, pertinent, activite, opportunite, citation, citation_verifiee, confiance, modele, prompt_version, tokens_entree, tokens_sortie) values ('68206191-21ce-4a9a-bb9b-aec10aba002c', '--- PAGE : https://www.jacquet-gestion.example/ ---
# Jacquet Gestion

Expertise comptable à Brie-Comte-Robert depuis 1991.

## Restauration

La plupart des restaurateurs que nous suivons facturent directement depuis leur logiciel de caisse. Nous les aidons à fiabiliser leurs clôtures.

--- PAGE : https://www.jacquet-gestion.example/missions ---
## Missions

- Tenue et révision comptable
- Bilans et liasses fiscales
- Paie et social
- Conseil en gestion et prévisionnel', true, 'Cabinet généraliste pour PME, restaurateurs et commerces de proximité.', 'Les restaurateurs facturent depuis leur caisse enregistreuse, ce qui demande un raccordement spécifique.', 'les restaurateurs que nous suivons facturent directement depuis leur logiciel de caisse', true, 'moyenne', 'claude-haiku-5-5', 'analyse_v1', 6320, 673);
insert into messages (prospect_id, objet, corps, prompt_version, decision, decide_at, envoye_at) values ('68206191-21ce-4a9a-bb9b-aec10aba002c', 'une question sur vos clients', 'Bonjour Nathalie,

Sur votre site, on lit : « Les restaurateurs que nous suivons facturent directement depuis leur logiciel de caisse ». Je développe des raccordements entre les outils de facturation existants et les plateformes agréées, pour que vos clients n''aient pas à changer de logiciel avant 2026. J''aimerais savoir si certains d''entre eux facturent depuis un outil difficile à remplacer. Une démonstration sur un export anonymisé est possible, et vous restez leur conseil sur le volet fiscal. Pourriez-vous m''accorder quinze minutes d''échange ?

Alex Durand
Développeur, raccordement à la facture électronique
https://alex-durand.example

Vos coordonnées professionnelles proviennent de sources publiques
(fiche Google, annuaire des entreprises, site de votre société).
Pour ne plus recevoir de message de ma part, répondez « stop ».', 'redaction_v1', 'en_attente', null, null);
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('bb3e7a46-7004-4e90-baaa-cb84baa5477d', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-3', 'Hamon & Associés', 'hamon-associes.example', 'https://www.hamon-associes.example', '01 47 58 33 38', '77176', 'Savigny-le-Temple', '000000003', 'Olivier', 'Marchal', 'olivier.marchal@hamon-associes.example', 'brouillon', null, 0, null, now() - interval '31 hours', now() - interval '15 hours' - interval '29 minutes');
insert into analyses (prospect_id, markdown_source, pertinent, activite, opportunite, citation, citation_verifiee, confiance, modele, prompt_version, tokens_entree, tokens_sortie) values ('bb3e7a46-7004-4e90-baaa-cb84baa5477d', '--- PAGE : https://www.hamon-associes.example/ ---
# Hamon & Associés

Expertise comptable à Savigny-le-Temple depuis 1989.

## Restauration

La plupart des restaurateurs que nous suivons facturent directement depuis leur logiciel de caisse. Nous les aidons à fiabiliser leurs clôtures.

--- PAGE : https://www.hamon-associes.example/missions ---
## Missions

- Tenue et révision comptable
- Bilans et liasses fiscales
- Paie et social
- Conseil en gestion et prévisionnel', true, 'Cabinet généraliste pour PME, restaurateurs et commerces de proximité.', 'Les restaurateurs facturent depuis leur caisse enregistreuse, ce qui demande un raccordement spécifique.', 'les restaurateurs que nous suivons facturent directement depuis leur logiciel de caisse', true, 'moyenne', 'claude-haiku-5-5', 'analyse_v1', 6524, 659);
insert into messages (prospect_id, objet, corps, prompt_version, decision, decide_at, envoye_at) values ('bb3e7a46-7004-4e90-baaa-cb84baa5477d', 'facturation de vos clients PME', 'Bonjour Olivier,

Votre site précise : « Les restaurateurs que nous suivons facturent directement depuis leur logiciel de caisse ». Je développe des raccordements entre les outils de facturation existants et les plateformes agréées, pour que vos clients n''aient pas à changer de logiciel avant 2026. J''aimerais savoir si certains d''entre eux facturent depuis un outil difficile à remplacer. Une démonstration sur un export anonymisé est possible, et vous restez leur conseil sur le volet fiscal. Pourriez-vous m''accorder quinze minutes d''échange ?

Alex Durand
Développeur, raccordement à la facture électronique
https://alex-durand.example

Vos coordonnées professionnelles proviennent de sources publiques
(fiche Google, annuaire des entreprises, site de votre société).
Pour ne plus recevoir de message de ma part, répondez « stop ».', 'redaction_v1', 'en_attente', null, null);
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('9c497f3e-d319-48f3-989f-7fc395dc128b', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-4', 'Rey & Associés', 'rey-associes.example', 'https://www.rey-associes.example', '01 48 56 82 21', '77400', 'Lagny-sur-Marne', '000000004', 'Hélène', 'Noël', 'helene.noel@rey-associes.example', 'brouillon', null, 0, null, now() - interval '32 hours', now() - interval '19 hours' - interval '23 minutes');
insert into analyses (prospect_id, markdown_source, pertinent, activite, opportunite, citation, citation_verifiee, confiance, modele, prompt_version, tokens_entree, tokens_sortie) values ('9c497f3e-d319-48f3-989f-7fc395dc128b', '--- PAGE : https://www.rey-associes.example/ ---
# Rey & Associés

Expertise comptable à Lagny-sur-Marne depuis 1989.

## Notre approche

Nous savons que certaines PME clientes produisent encore leurs factures sur tableur. Nous les accompagnons vers des outils plus sûrs, à leur rythme.

--- PAGE : https://www.rey-associes.example/missions ---
## Missions

- Tenue et révision comptable
- Bilans et liasses fiscales
- Paie et social
- Conseil en gestion et prévisionnel', true, 'Expertise comptable et paie pour PME industrielles et de négoce.', 'Des clients émettent leurs factures depuis un ERP ou un tableur maison.', 'certaines PME clientes produisent encore leurs factures sur tableur', true, 'haute', 'claude-haiku-5-5', 'analyse_v1', 5437, 550);
insert into messages (prospect_id, objet, corps, prompt_version, decision, decide_at, envoye_at) values ('9c497f3e-d319-48f3-989f-7fc395dc128b', 'facture électronique et logiciels métier', 'Bonjour Hélène,

Votre site précise : « Certaines PME clientes produisent encore leurs factures sur tableur ». Je suis développeur et je relie l''outil où naissent les factures à une plateforme agréée, sans changer leurs habitudes. Certains de vos clients PME facturent-ils depuis un outil qu''un logiciel de facturation standard ne remplacera pas ? Je peux vous montrer le principe sur un export anonymisé. Le cabinet reste votre conseil sur la partie fiscale. Auriez-vous quinze minutes cette semaine ou la suivante ?

Alex Durand
Développeur, raccordement à la facture électronique
https://alex-durand.example

Vos coordonnées professionnelles proviennent de sources publiques
(fiche Google, annuaire des entreprises, site de votre société).
Pour ne plus recevoir de message de ma part, répondez « stop ».', 'redaction_v1', 'en_attente', null, null);
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('2016db01-c37f-4579-90ba-5a80b31d00aa', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-5', 'Fiduciaire Huet', 'fiduciaire-huet.example', 'https://www.fiduciaire-huet.example', '01 58 45 47 64', '77380', 'Combs-la-Ville', '000000005', 'Isabelle', 'Morel', 'isabelle.morel@fiduciaire-huet.example', 'brouillon', null, 0, null, now() - interval '119 hours', now() - interval '13 hours' - interval '26 minutes');
insert into analyses (prospect_id, markdown_source, pertinent, activite, opportunite, citation, citation_verifiee, confiance, modele, prompt_version, tokens_entree, tokens_sortie) values ('2016db01-c37f-4579-90ba-5a80b31d00aa', '--- PAGE : https://www.fiduciaire-huet.example/ ---
# Fiduciaire Huet

Expertise comptable à Combs-la-Ville depuis 2005.

## Notre approche

Nous savons que certaines PME clientes produisent encore leurs factures sur tableur. Nous les accompagnons vers des outils plus sûrs, à leur rythme.

--- PAGE : https://www.fiduciaire-huet.example/missions ---
## Missions

- Tenue et révision comptable
- Bilans et liasses fiscales
- Paie et social
- Conseil en gestion et prévisionnel', true, 'Expertise comptable et paie pour PME industrielles et de négoce.', 'Des clients émettent leurs factures depuis un ERP ou un tableur maison.', 'certaines PME clientes produisent encore leurs factures sur tableur', true, 'moyenne', 'claude-haiku-5-5', 'analyse_v1', 6682, 746);
insert into messages (prospect_id, objet, corps, prompt_version, decision, decide_at, envoye_at) values ('2016db01-c37f-4579-90ba-5a80b31d00aa', 'facturation de vos clients PME', 'Bonjour Isabelle,

Sur votre site, on lit : « Certaines PME clientes produisent encore leurs factures sur tableur ». Je suis développeur et je relie l''outil où naissent les factures à une plateforme agréée, sans changer leurs habitudes. Certains de vos clients PME facturent-ils depuis un outil qu''un logiciel de facturation standard ne remplacera pas ? Je peux vous montrer le principe sur un export anonymisé. Le cabinet reste votre conseil sur la partie fiscale. Auriez-vous quinze minutes cette semaine ou la suivante ?

Alex Durand
Développeur, raccordement à la facture électronique
https://alex-durand.example

Vos coordonnées professionnelles proviennent de sources publiques
(fiche Google, annuaire des entreprises, site de votre société).
Pour ne plus recevoir de message de ma part, répondez « stop ».', 'redaction_v1', 'en_attente', null, null);
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('80d3182a-6a29-4b29-b1a3-b7188cdedc45', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-6', 'Fiduciaire Aubert', 'fiduciaire-aubert.example', 'https://www.fiduciaire-aubert.example', '01 66 40 66 48', '77100', 'Meaux', '000000006', 'Pierre', 'Masson', 'pierre.masson@fiduciaire-aubert.example', 'brouillon', null, 0, null, now() - interval '98 hours', now() - interval '20 hours' - interval '46 minutes');
insert into analyses (prospect_id, markdown_source, pertinent, activite, opportunite, citation, citation_verifiee, confiance, modele, prompt_version, tokens_entree, tokens_sortie) values ('80d3182a-6a29-4b29-b1a3-b7188cdedc45', '--- PAGE : https://www.fiduciaire-aubert.example/ ---
# Fiduciaire Aubert

Expertise comptable à Meaux depuis 2003.

## Artisans et bâtiment

Depuis vingt ans, nos clients artisans du bâtiment éditent leurs devis et factures depuis leur logiciel métier ; nous récupérons chaque mois leurs exports.

--- PAGE : https://www.fiduciaire-aubert.example/missions ---
## Missions

- Tenue et révision comptable
- Bilans et liasses fiscales
- Paie et social
- Conseil en gestion et prévisionnel', true, 'Expertise comptable pour TPE et PME du bâtiment et de l''artisanat.', 'Les artisans établissent souvent leurs devis et factures dans un logiciel métier du bâtiment.', 'nos clients artisans du bâtiment éditent leurs devis et factures depuis leur logiciel métier', true, 'moyenne', 'claude-haiku-5-5', 'analyse_v1', 5888, 530);
insert into messages (prospect_id, objet, corps, prompt_version, decision, decide_at, envoye_at) values ('80d3182a-6a29-4b29-b1a3-b7188cdedc45', 'facture électronique et logiciels métier', 'Bonjour Pierre,

Sur votre site, on lit : « Nos clients artisans du bâtiment éditent leurs devis et factures depuis leur logiciel métier ». Je suis développeur et je relie l''outil où naissent les factures à une plateforme agréée, sans changer leurs habitudes. Certains de vos clients PME facturent-ils depuis un outil qu''un logiciel de facturation standard ne remplacera pas ? Je peux vous montrer le principe sur un export anonymisé. Le cabinet reste votre conseil sur la partie fiscale. Auriez-vous quinze minutes cette semaine ou la suivante ?

Alex Durand
Développeur, raccordement à la facture électronique
https://alex-durand.example

Vos coordonnées professionnelles proviennent de sources publiques
(fiche Google, annuaire des entreprises, site de votre société).
Pour ne plus recevoir de message de ma part, répondez « stop ».', 'redaction_v1', 'en_attente', null, null);
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('3c37469b-8806-4241-95d0-3ec5a5417f80', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-7', 'Fiduciaire Vasseur', 'fiduciaire-vasseur.example', 'https://www.fiduciaire-vasseur.example', '01 77 13 22 98', '77680', 'Roissy-en-Brie', '000000007', 'Olivier', 'Besnard', 'olivier.besnard@fiduciaire-vasseur.example', 'brouillon', null, 0, null, now() - interval '65 hours', now() - interval '6 hours' - interval '57 minutes');
insert into analyses (prospect_id, markdown_source, pertinent, activite, opportunite, citation, citation_verifiee, confiance, modele, prompt_version, tokens_entree, tokens_sortie) values ('3c37469b-8806-4241-95d0-3ec5a5417f80', '--- PAGE : https://www.fiduciaire-vasseur.example/ ---
# Fiduciaire Vasseur

Expertise comptable à Roissy-en-Brie depuis 1999.

## Restauration

La plupart des restaurateurs que nous suivons facturent directement depuis leur logiciel de caisse. Nous les aidons à fiabiliser leurs clôtures.

--- PAGE : https://www.fiduciaire-vasseur.example/missions ---
## Missions

- Tenue et révision comptable
- Bilans et liasses fiscales
- Paie et social
- Conseil en gestion et prévisionnel', true, 'Cabinet généraliste pour PME, restaurateurs et commerces de proximité.', 'Les restaurateurs facturent depuis leur caisse enregistreuse, ce qui demande un raccordement spécifique.', 'les restaurateurs que nous suivons facturent directement depuis leur logiciel de caisse', true, 'moyenne', 'claude-haiku-5-5', 'analyse_v1', 4979, 695);
insert into messages (prospect_id, objet, corps, prompt_version, decision, decide_at, envoye_at) values ('3c37469b-8806-4241-95d0-3ec5a5417f80', 'outils de facturation de vos clients', 'Bonjour Olivier,

Sur votre site, on lit : « Les restaurateurs que nous suivons facturent directement depuis leur logiciel de caisse ». Je développe des raccordements entre les outils de facturation existants et les plateformes agréées, pour que vos clients n''aient pas à changer de logiciel avant 2026. J''aimerais savoir si certains d''entre eux facturent depuis un outil difficile à remplacer. Une démonstration sur un export anonymisé est possible, et vous restez leur conseil sur le volet fiscal. Pourriez-vous m''accorder quinze minutes d''échange ?

Alex Durand
Développeur, raccordement à la facture électronique
https://alex-durand.example

Vos coordonnées professionnelles proviennent de sources publiques
(fiche Google, annuaire des entreprises, site de votre société).
Pour ne plus recevoir de message de ma part, répondez « stop ».', 'redaction_v1', 'en_attente', null, null);
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('fc058de7-404d-4fb3-b049-2f96fbbc7c6e', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-8', 'Fiduciaire Lemaire', 'fiduciaire-lemaire.example', 'https://www.fiduciaire-lemaire.example', '01 66 34 81 39', '94100', 'Saint-Maur-des-Fossés', '000000008', 'Julien', 'Langlois', 'julien.langlois@fiduciaire-lemaire.example', 'brouillon', null, 0, null, now() - interval '135 hours', now() - interval '13 hours' - interval '54 minutes');
insert into analyses (prospect_id, markdown_source, pertinent, activite, opportunite, citation, citation_verifiee, confiance, modele, prompt_version, tokens_entree, tokens_sortie) values ('fc058de7-404d-4fb3-b049-2f96fbbc7c6e', '--- PAGE : https://www.fiduciaire-lemaire.example/ ---
# Fiduciaire Lemaire

Expertise comptable à Saint-Maur-des-Fossés depuis 2008.

## Notre approche

Nous savons que certaines PME clientes produisent encore leurs factures sur tableur. Nous les accompagnons vers des outils plus sûrs, à leur rythme.

--- PAGE : https://www.fiduciaire-lemaire.example/missions ---
## Missions

- Tenue et révision comptable
- Bilans et liasses fiscales
- Paie et social
- Conseil en gestion et prévisionnel', true, 'Expertise comptable et paie pour PME industrielles et de négoce.', 'Des clients émettent leurs factures depuis un ERP ou un tableur maison.', 'certaines PME clientes produisent encore leurs factures sur tableur', true, 'moyenne', 'claude-haiku-5-5', 'analyse_v1', 5582, 458);
insert into messages (prospect_id, objet, corps, prompt_version, decision, decide_at, envoye_at) values ('fc058de7-404d-4fb3-b049-2f96fbbc7c6e', 'facture électronique et logiciels métier', 'Bonjour Julien,

Votre site précise : « Certaines PME clientes produisent encore leurs factures sur tableur ». Je suis développeur et je relie l''outil où naissent les factures à une plateforme agréée, sans changer leurs habitudes. Certains de vos clients PME facturent-ils depuis un outil qu''un logiciel de facturation standard ne remplacera pas ? Je peux vous montrer le principe sur un export anonymisé. Le cabinet reste votre conseil sur la partie fiscale. Auriez-vous quinze minutes cette semaine ou la suivante ?

Alex Durand
Développeur, raccordement à la facture électronique
https://alex-durand.example

Vos coordonnées professionnelles proviennent de sources publiques
(fiche Google, annuaire des entreprises, site de votre société).
Pour ne plus recevoir de message de ma part, répondez « stop ».', 'redaction_v1', 'en_attente', null, null);
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('9a74691b-42b0-4d71-8331-6804cbc34274', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-9', 'Masson Conseil et Audit', 'masson-conseil-et-audit.example', 'https://www.masson-conseil-et-audit.example', '01 56 82 17 24', '94000', 'Créteil', '000000009', 'Olivier', 'Vasseur', 'olivier.vasseur@masson-conseil-et-audit.example', 'brouillon', null, 0, null, now() - interval '26 hours', now() - interval '14 hours' - interval '34 minutes');
insert into analyses (prospect_id, markdown_source, pertinent, activite, opportunite, citation, citation_verifiee, confiance, modele, prompt_version, tokens_entree, tokens_sortie) values ('9a74691b-42b0-4d71-8331-6804cbc34274', '--- PAGE : https://www.masson-conseil-et-audit.example/ ---
# Masson Conseil et Audit

Expertise comptable à Créteil depuis 2007.

## Artisans et bâtiment

Depuis vingt ans, nos clients artisans du bâtiment éditent leurs devis et factures depuis leur logiciel métier ; nous récupérons chaque mois leurs exports.

--- PAGE : https://www.masson-conseil-et-audit.example/missions ---
## Missions

- Tenue et révision comptable
- Bilans et liasses fiscales
- Paie et social
- Conseil en gestion et prévisionnel', true, 'Expertise comptable pour TPE et PME du bâtiment et de l''artisanat.', 'Les artisans établissent souvent leurs devis et factures dans un logiciel métier du bâtiment.', 'nos clients artisans du bâtiment éditent leurs devis et factures depuis leur logiciel métier', true, 'moyenne', 'claude-haiku-5-5', 'analyse_v1', 6425, 500);
insert into messages (prospect_id, objet, corps, prompt_version, decision, decide_at, envoye_at) values ('9a74691b-42b0-4d71-8331-6804cbc34274', 'une question sur vos clients', 'Bonjour Olivier,

Votre site précise : « Nos clients artisans du bâtiment éditent leurs devis et factures depuis leur logiciel métier ». Je développe des raccordements entre les outils de facturation existants et les plateformes agréées, pour que vos clients n''aient pas à changer de logiciel avant 2026. J''aimerais savoir si certains d''entre eux facturent depuis un outil difficile à remplacer. Une démonstration sur un export anonymisé est possible, et vous restez leur conseil sur le volet fiscal. Pourriez-vous m''accorder quinze minutes d''échange ?

Alex Durand
Développeur, raccordement à la facture électronique
https://alex-durand.example

Vos coordonnées professionnelles proviennent de sources publiques
(fiche Google, annuaire des entreprises, site de votre société).
Pour ne plus recevoir de message de ma part, répondez « stop ».', 'redaction_v1', 'en_attente', null, null);
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('31e1eb65-e5cd-4fa8-a3f1-bef0e176dde8', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-10', 'Schmitt Expertise Comptable', 'schmitt-expertise-comptable.example', 'https://www.schmitt-expertise-comptable.example', '01 43 80 10 65', '77340', 'Pontault-Combault', '000000010', 'Hélène', 'Delorme', 'helene.delorme@schmitt-expertise-comptable.example', 'brouillon', null, 0, null, now() - interval '33 hours', now() - interval '10 hours' - interval '55 minutes');
insert into analyses (prospect_id, markdown_source, pertinent, activite, opportunite, citation, citation_verifiee, confiance, modele, prompt_version, tokens_entree, tokens_sortie) values ('31e1eb65-e5cd-4fa8-a3f1-bef0e176dde8', '--- PAGE : https://www.schmitt-expertise-comptable.example/ ---
# Schmitt Expertise Comptable

Expertise comptable à Pontault-Combault depuis 2000.

## Notre approche

Nous savons que certaines PME clientes produisent encore leurs factures sur tableur. Nous les accompagnons vers des outils plus sûrs, à leur rythme.

--- PAGE : https://www.schmitt-expertise-comptable.example/missions ---
## Missions

- Tenue et révision comptable
- Bilans et liasses fiscales
- Paie et social
- Conseil en gestion et prévisionnel', true, 'Expertise comptable et paie pour PME industrielles et de négoce.', 'Des clients émettent leurs factures depuis un ERP ou un tableur maison.', 'certaines PME clientes produisent encore leurs factures sur tableur', true, 'haute', 'claude-haiku-5-5', 'analyse_v1', 6973, 443);
insert into messages (prospect_id, objet, corps, prompt_version, decision, decide_at, envoye_at) values ('31e1eb65-e5cd-4fa8-a3f1-bef0e176dde8', 'une question sur vos clients', 'Bonjour Hélène,

Sur votre site, on lit : « Certaines PME clientes produisent encore leurs factures sur tableur ». Je développe des raccordements entre les outils de facturation existants et les plateformes agréées, pour que vos clients n''aient pas à changer de logiciel avant 2026. J''aimerais savoir si certains d''entre eux facturent depuis un outil difficile à remplacer. Une démonstration sur un export anonymisé est possible, et vous restez leur conseil sur le volet fiscal. Pourriez-vous m''accorder quinze minutes d''échange ?

Alex Durand
Développeur, raccordement à la facture électronique
https://alex-durand.example

Vos coordonnées professionnelles proviennent de sources publiques
(fiche Google, annuaire des entreprises, site de votre société).
Pour ne plus recevoir de message de ma part, répondez « stop ».', 'redaction_v1', 'en_attente', null, null);
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('626771fa-8b30-4b53-b82a-5669d3143e90', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-11', 'Marchal Expertise Comptable', 'marchal-expertise-comptable.example', 'https://www.marchal-expertise-comptable.example', '01 76 84 98 25', '77380', 'Combs-la-Ville', '000000011', 'Thomas', 'Gauthier', 'thomas.gauthier@marchal-expertise-comptable.example', 'brouillon', null, 0, null, now() - interval '58 hours', now() - interval '23 hours' - interval '1 minutes');
insert into analyses (prospect_id, markdown_source, pertinent, activite, opportunite, citation, citation_verifiee, confiance, modele, prompt_version, tokens_entree, tokens_sortie) values ('626771fa-8b30-4b53-b82a-5669d3143e90', '--- PAGE : https://www.marchal-expertise-comptable.example/ ---
# Marchal Expertise Comptable

Expertise comptable à Combs-la-Ville depuis 1986.

## Actualités

Réforme 2026 : nous préparons nos clients à la généralisation de la facture électronique et au choix de leur plateforme agréée.

--- PAGE : https://www.marchal-expertise-comptable.example/missions ---
## Missions

- Tenue et révision comptable
- Bilans et liasses fiscales
- Paie et social
- Conseil en gestion et prévisionnel', true, 'Cabinet orienté professions libérales et sociétés de services, avec une offre de conseil en gestion.', 'Le cabinet prépare déjà ses clients à la réforme de la facture électronique.', 'Nous préparons nos clients à la généralisation de la facture électronique', true, 'haute', 'claude-haiku-5-5', 'analyse_v1', 6282, 453);
insert into messages (prospect_id, objet, corps, prompt_version, decision, decide_at, envoye_at) values ('626771fa-8b30-4b53-b82a-5669d3143e90', 'une question sur vos clients', 'Bonjour Thomas,

J''ai lu sur votre site : « Nous préparons nos clients à la généralisation de la facture électronique ». Je développe des raccordements entre les outils de facturation existants et les plateformes agréées, pour que vos clients n''aient pas à changer de logiciel avant 2026. J''aimerais savoir si certains d''entre eux facturent depuis un outil difficile à remplacer. Une démonstration sur un export anonymisé est possible, et vous restez leur conseil sur le volet fiscal. Pourriez-vous m''accorder quinze minutes d''échange ?

Alex Durand
Développeur, raccordement à la facture électronique
https://alex-durand.example

Vos coordonnées professionnelles proviennent de sources publiques
(fiche Google, annuaire des entreprises, site de votre société).
Pour ne plus recevoir de message de ma part, répondez « stop ».', 'redaction_v1', 'en_attente', null, null);
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('c70017ff-489c-45da-a215-4e06ee90179d', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-12', 'Garnier Conseil et Audit', 'garnier-conseil-et-audit.example', 'https://www.garnier-conseil-et-audit.example', '01 59 18 71 92', '94000', 'Créteil', '000000012', 'Stéphane', 'Barbier', 'stephane.barbier@garnier-conseil-et-audit.example', 'brouillon', null, 0, null, now() - interval '61 hours', now() - interval '5 hours' - interval '15 minutes');
insert into analyses (prospect_id, markdown_source, pertinent, activite, opportunite, citation, citation_verifiee, confiance, modele, prompt_version, tokens_entree, tokens_sortie) values ('c70017ff-489c-45da-a215-4e06ee90179d', '--- PAGE : https://www.garnier-conseil-et-audit.example/ ---
# Garnier Conseil et Audit

Expertise comptable à Créteil depuis 2001.

## Notre approche

Nous savons que certaines PME clientes produisent encore leurs factures sur tableur. Nous les accompagnons vers des outils plus sûrs, à leur rythme.

--- PAGE : https://www.garnier-conseil-et-audit.example/missions ---
## Missions

- Tenue et révision comptable
- Bilans et liasses fiscales
- Paie et social
- Conseil en gestion et prévisionnel', true, 'Expertise comptable et paie pour PME industrielles et de négoce.', 'Des clients émettent leurs factures depuis un ERP ou un tableur maison.', 'certaines PME clientes produisent encore leurs factures sur tableur', true, 'moyenne', 'claude-haiku-5-5', 'analyse_v1', 6928, 424);
insert into messages (prospect_id, objet, corps, prompt_version, decision, decide_at, envoye_at) values ('c70017ff-489c-45da-a215-4e06ee90179d', 'une question sur vos clients', 'Bonjour Stéphane,

Sur votre site, on lit : « Certaines PME clientes produisent encore leurs factures sur tableur ». Je développe des raccordements entre les outils de facturation existants et les plateformes agréées, pour que vos clients n''aient pas à changer de logiciel avant 2026. J''aimerais savoir si certains d''entre eux facturent depuis un outil difficile à remplacer. Une démonstration sur un export anonymisé est possible, et vous restez leur conseil sur le volet fiscal. Pourriez-vous m''accorder quinze minutes d''échange ?

Alex Durand
Développeur, raccordement à la facture électronique
https://alex-durand.example

Vos coordonnées professionnelles proviennent de sources publiques
(fiche Google, annuaire des entreprises, site de votre société).
Pour ne plus recevoir de message de ma part, répondez « stop ».', 'redaction_v1', 'en_attente', null, null);
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('720ea4db-16ff-4817-9e35-95e7e34d0e31', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-13', 'Atelier comptable Langlois', 'atelier-comptable-langlois.example', 'https://www.atelier-comptable-langlois.example', '01 62 75 95 16', '77120', 'Coulommiers', '000000013', 'Céline', 'Hamon', 'celine.hamon@atelier-comptable-langlois.example', 'brouillon', null, 0, null, now() - interval '84 hours', now() - interval '1 hours' - interval '58 minutes');
insert into analyses (prospect_id, markdown_source, pertinent, activite, opportunite, citation, citation_verifiee, confiance, modele, prompt_version, tokens_entree, tokens_sortie) values ('720ea4db-16ff-4817-9e35-95e7e34d0e31', '--- PAGE : https://www.atelier-comptable-langlois.example/ ---
# Atelier comptable Langlois

Expertise comptable à Coulommiers depuis 2007.

## Nos clients

Nous accompagnons de nombreux commerçants qui vendent en ligne et facturent depuis leur boutique. Nous prenons en charge leur TVA, leurs déclarations et leur bilan annuel.

--- PAGE : https://www.atelier-comptable-langlois.example/missions ---
## Missions

- Tenue et révision comptable
- Bilans et liasses fiscales
- Paie et social
- Conseil en gestion et prévisionnel', true, 'Cabinet qui accompagne commerçants, artisans et PME de l''est francilien, de la tenue au bilan.', 'Une partie des clients vend en ligne et exporte ses factures depuis sa boutique.', 'Nous accompagnons de nombreux commerçants qui vendent en ligne et facturent depuis leur boutique', true, 'moyenne', 'claude-haiku-5-5', 'analyse_v1', 5204, 552);
insert into messages (prospect_id, objet, corps, prompt_version, decision, decide_at, envoye_at) values ('720ea4db-16ff-4817-9e35-95e7e34d0e31', 'facturation de vos clients PME', 'Bonjour Céline,

Votre site précise : « Nous accompagnons de nombreux commerçants qui vendent en ligne et facturent depuis leur boutique ». Je développe des raccordements entre les outils de facturation existants et les plateformes agréées, pour que vos clients n''aient pas à changer de logiciel avant 2026. J''aimerais savoir si certains d''entre eux facturent depuis un outil difficile à remplacer. Une démonstration sur un export anonymisé est possible, et vous restez leur conseil sur le volet fiscal. Pourriez-vous m''accorder quinze minutes d''échange ?

Alex Durand
Développeur, raccordement à la facture électronique
https://alex-durand.example

Vos coordonnées professionnelles proviennent de sources publiques
(fiche Google, annuaire des entreprises, site de votre société).
Pour ne plus recevoir de message de ma part, répondez « stop ».', 'redaction_v1', 'en_attente', null, null);
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('f08809dc-4f1e-4b9a-8094-add07df2fa7c', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-14', 'Mallet Expertise Comptable', 'mallet-expertise-comptable.example', 'https://www.mallet-expertise-comptable.example', '01 63 20 85 17', '93000', 'Bobigny', '000000014', 'Stéphane', 'Morel', 'stephane.morel@mallet-expertise-comptable.example', 'brouillon', null, 0, null, now() - interval '129 hours', now() - interval '13 hours' - interval '38 minutes');
insert into analyses (prospect_id, markdown_source, pertinent, activite, opportunite, citation, citation_verifiee, confiance, modele, prompt_version, tokens_entree, tokens_sortie) values ('f08809dc-4f1e-4b9a-8094-add07df2fa7c', '--- PAGE : https://www.mallet-expertise-comptable.example/ ---
# Mallet Expertise Comptable

Expertise comptable à Bobigny depuis 2017.

## Artisans et bâtiment

Depuis vingt ans, nos clients artisans du bâtiment éditent leurs devis et factures depuis leur logiciel métier ; nous récupérons chaque mois leurs exports.

--- PAGE : https://www.mallet-expertise-comptable.example/missions ---
## Missions

- Tenue et révision comptable
- Bilans et liasses fiscales
- Paie et social
- Conseil en gestion et prévisionnel', true, 'Expertise comptable pour TPE et PME du bâtiment et de l''artisanat.', 'Les artisans établissent souvent leurs devis et factures dans un logiciel métier du bâtiment.', 'nos clients artisans du bâtiment éditent leurs devis et factures depuis leur logiciel métier', true, 'moyenne', 'claude-haiku-5-5', 'analyse_v1', 5733, 645);
insert into messages (prospect_id, objet, corps, prompt_version, decision, decide_at, envoye_at) values ('f08809dc-4f1e-4b9a-8094-add07df2fa7c', 'vos clients et la facture électronique', 'Bonjour Stéphane,

Sur votre site, on lit : « Nos clients artisans du bâtiment éditent leurs devis et factures depuis leur logiciel métier ». Je développe des raccordements entre les outils de facturation existants et les plateformes agréées, pour que vos clients n''aient pas à changer de logiciel avant 2026. J''aimerais savoir si certains d''entre eux facturent depuis un outil difficile à remplacer. Une démonstration sur un export anonymisé est possible, et vous restez leur conseil sur le volet fiscal. Pourriez-vous m''accorder quinze minutes d''échange ?

Alex Durand
Développeur, raccordement à la facture électronique
https://alex-durand.example

Vos coordonnées professionnelles proviennent de sources publiques
(fiche Google, annuaire des entreprises, site de votre société).
Pour ne plus recevoir de message de ma part, répondez « stop ».', 'redaction_v1', 'en_attente', null, null);
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('65bb824c-d99d-423f-9b68-e90de25ba5eb', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-15', 'Lebrun Conseil et Audit', 'lebrun-conseil-et-audit.example', 'https://www.lebrun-conseil-et-audit.example', '01 50 82 94 15', '77330', 'Ozoir-la-Ferrière', '000000015', 'Sophie', 'Besnard', 'sophie.besnard@lebrun-conseil-et-audit.example', 'brouillon', null, 0, null, now() - interval '133 hours', now() - interval '4 hours' - interval '15 minutes');
insert into analyses (prospect_id, markdown_source, pertinent, activite, opportunite, citation, citation_verifiee, confiance, modele, prompt_version, tokens_entree, tokens_sortie) values ('65bb824c-d99d-423f-9b68-e90de25ba5eb', '--- PAGE : https://www.lebrun-conseil-et-audit.example/ ---
# Lebrun Conseil et Audit

Expertise comptable à Ozoir-la-Ferrière depuis 1994.

## Artisans et bâtiment

Depuis vingt ans, nos clients artisans du bâtiment éditent leurs devis et factures depuis leur logiciel métier ; nous récupérons chaque mois leurs exports.

--- PAGE : https://www.lebrun-conseil-et-audit.example/missions ---
## Missions

- Tenue et révision comptable
- Bilans et liasses fiscales
- Paie et social
- Conseil en gestion et prévisionnel', true, 'Expertise comptable pour TPE et PME du bâtiment et de l''artisanat.', 'Les artisans établissent souvent leurs devis et factures dans un logiciel métier du bâtiment.', 'nos clients artisans du bâtiment éditent leurs devis et factures depuis leur logiciel métier', true, 'moyenne', 'claude-haiku-5-5', 'analyse_v1', 6181, 461);
insert into messages (prospect_id, objet, corps, prompt_version, decision, decide_at, envoye_at) values ('65bb824c-d99d-423f-9b68-e90de25ba5eb', 'outils de facturation de vos clients', 'Bonjour Sophie,

J''ai lu sur votre site : « Nos clients artisans du bâtiment éditent leurs devis et factures depuis leur logiciel métier ». Je développe des raccordements entre les outils de facturation existants et les plateformes agréées, pour que vos clients n''aient pas à changer de logiciel avant 2026. J''aimerais savoir si certains d''entre eux facturent depuis un outil difficile à remplacer. Une démonstration sur un export anonymisé est possible, et vous restez leur conseil sur le volet fiscal. Pourriez-vous m''accorder quinze minutes d''échange ?

Alex Durand
Développeur, raccordement à la facture électronique
https://alex-durand.example

Vos coordonnées professionnelles proviennent de sources publiques
(fiche Google, annuaire des entreprises, site de votre société).
Pour ne plus recevoir de message de ma part, répondez « stop ».', 'redaction_v1', 'en_attente', null, null);
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('5b1c89c3-a485-41ec-970a-ec853ae20b4b', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-16', 'Schmitt Gestion', 'schmitt-gestion.example', 'https://www.schmitt-gestion.example', '01 54 72 93 35', '77000', 'Melun', '000000016', 'Karine', 'Aubert', 'karine.aubert@schmitt-gestion.example', 'brouillon', null, 0, null, now() - interval '56 hours', now() - interval '19 hours' - interval '21 minutes');
insert into analyses (prospect_id, markdown_source, pertinent, activite, opportunite, citation, citation_verifiee, confiance, modele, prompt_version, tokens_entree, tokens_sortie) values ('5b1c89c3-a485-41ec-970a-ec853ae20b4b', '--- PAGE : https://www.schmitt-gestion.example/ ---
# Schmitt Gestion

Expertise comptable à Melun depuis 2007.

## Nos clients

Nous accompagnons de nombreux commerçants qui vendent en ligne et facturent depuis leur boutique. Nous prenons en charge leur TVA, leurs déclarations et leur bilan annuel.

--- PAGE : https://www.schmitt-gestion.example/missions ---
## Missions

- Tenue et révision comptable
- Bilans et liasses fiscales
- Paie et social
- Conseil en gestion et prévisionnel', true, 'Cabinet qui accompagne commerçants, artisans et PME de l''est francilien, de la tenue au bilan.', 'Une partie des clients vend en ligne et exporte ses factures depuis sa boutique.', 'Nous accompagnons de nombreux commerçants qui vendent en ligne et facturent depuis leur boutique', true, 'moyenne', 'claude-haiku-5-5', 'analyse_v1', 6328, 511);
insert into messages (prospect_id, objet, corps, prompt_version, decision, decide_at, envoye_at) values ('5b1c89c3-a485-41ec-970a-ec853ae20b4b', 'une question sur vos clients', 'Bonjour Karine,

Votre site précise : « Nous accompagnons de nombreux commerçants qui vendent en ligne et facturent depuis leur boutique ». Je suis développeur et je relie l''outil où naissent les factures à une plateforme agréée, sans changer leurs habitudes. Certains de vos clients PME facturent-ils depuis un outil qu''un logiciel de facturation standard ne remplacera pas ? Je peux vous montrer le principe sur un export anonymisé. Le cabinet reste votre conseil sur la partie fiscale. Auriez-vous quinze minutes cette semaine ou la suivante ?

Alex Durand
Développeur, raccordement à la facture électronique
https://alex-durand.example

Vos coordonnées professionnelles proviennent de sources publiques
(fiche Google, annuaire des entreprises, site de votre société).
Pour ne plus recevoir de message de ma part, répondez « stop ».', 'redaction_v1', 'en_attente', null, null);
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('09155c7f-f6b3-454c-bfea-89953d252331', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-17', 'Marchal Gestion', 'marchal-gestion.example', 'https://www.marchal-gestion.example', '01 69 12 38 62', '77500', 'Chelles', '000000017', 'Sandrine', 'Charpentier', 'sandrine.charpentier@marchal-gestion.example', 'brouillon', null, 0, null, now() - interval '39 hours', now() - interval '19 hours' - interval '25 minutes');
insert into analyses (prospect_id, markdown_source, pertinent, activite, opportunite, citation, citation_verifiee, confiance, modele, prompt_version, tokens_entree, tokens_sortie) values ('09155c7f-f6b3-454c-bfea-89953d252331', '--- PAGE : https://www.marchal-gestion.example/ ---
# Marchal Gestion

Expertise comptable à Chelles depuis 2012.

## Artisans et bâtiment

Depuis vingt ans, nos clients artisans du bâtiment éditent leurs devis et factures depuis leur logiciel métier ; nous récupérons chaque mois leurs exports.

--- PAGE : https://www.marchal-gestion.example/missions ---
## Missions

- Tenue et révision comptable
- Bilans et liasses fiscales
- Paie et social
- Conseil en gestion et prévisionnel', true, 'Expertise comptable pour TPE et PME du bâtiment et de l''artisanat.', 'Les artisans établissent souvent leurs devis et factures dans un logiciel métier du bâtiment.', 'nos clients artisans du bâtiment éditent leurs devis et factures depuis leur logiciel métier', true, 'haute', 'claude-haiku-5-5', 'analyse_v1', 5453, 625);
insert into messages (prospect_id, objet, corps, prompt_version, decision, decide_at, envoye_at) values ('09155c7f-f6b3-454c-bfea-89953d252331', 'outils de facturation de vos clients', 'Bonjour Sandrine,

Votre site précise : « Nos clients artisans du bâtiment éditent leurs devis et factures depuis leur logiciel métier ». Je développe des raccordements entre les outils de facturation existants et les plateformes agréées, pour que vos clients n''aient pas à changer de logiciel avant 2026. J''aimerais savoir si certains d''entre eux facturent depuis un outil difficile à remplacer. Une démonstration sur un export anonymisé est possible, et vous restez leur conseil sur le volet fiscal. Pourriez-vous m''accorder quinze minutes d''échange ?

Alex Durand
Développeur, raccordement à la facture électronique
https://alex-durand.example

Vos coordonnées professionnelles proviennent de sources publiques
(fiche Google, annuaire des entreprises, site de votre société).
Pour ne plus recevoir de message de ma part, répondez « stop ».', 'redaction_v1', 'en_attente', null, null);
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('a33f7219-be4b-4ac1-83c7-081663ad3c48', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-18', 'Cabinet Barbier', 'cabinet-barbier.example', 'https://www.cabinet-barbier.example', '01 41 27 21 68', '77160', 'Provins', '000000018', 'Nathalie', 'Mallet', 'nathalie.mallet@cabinet-barbier.example', 'analyse', null, 0, null, now() - interval '54 hours', now() - interval '5 hours' - interval '26 minutes');
insert into analyses (prospect_id, markdown_source, pertinent, activite, opportunite, citation, citation_verifiee, confiance, modele, prompt_version, tokens_entree, tokens_sortie) values ('a33f7219-be4b-4ac1-83c7-081663ad3c48', '--- PAGE : https://www.cabinet-barbier.example/ ---
# Cabinet Barbier

Expertise comptable à Provins depuis 1997.

## Actualités

Réforme 2026 : nous préparons nos clients à la généralisation de la facture électronique et au choix de leur plateforme agréée.

--- PAGE : https://www.cabinet-barbier.example/missions ---
## Missions

- Tenue et révision comptable
- Bilans et liasses fiscales
- Paie et social
- Conseil en gestion et prévisionnel', true, 'Cabinet orienté professions libérales et sociétés de services, avec une offre de conseil en gestion.', 'Le cabinet prépare déjà ses clients à la réforme de la facture électronique.', 'Nous préparons nos clients à la généralisation de la facture électronique', true, 'moyenne', 'claude-haiku-5-5', 'analyse_v1', 4994, 627);
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('74a3f006-879f-4fb2-9518-8b0ec91ff3ce', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-19', 'Brunet Conseil et Audit', 'brunet-conseil-et-audit.example', 'https://www.brunet-conseil-et-audit.example', '01 56 88 15 91', '77300', 'Fontainebleau', '000000019', 'Olivier', 'Langlois', 'olivier.langlois@brunet-conseil-et-audit.example', 'scrape', null, 0, null, now() - interval '78 hours', now() - interval '54 hours' - interval '51 minutes');
insert into analyses (prospect_id, markdown_source) values ('74a3f006-879f-4fb2-9518-8b0ec91ff3ce', '--- PAGE : https://www.brunet-conseil-et-audit.example/ ---
# Brunet Conseil et Audit

Expertise comptable à Fontainebleau depuis 2018.

## Actualités

Réforme 2026 : nous préparons nos clients à la généralisation de la facture électronique et au choix de leur plateforme agréée.

--- PAGE : https://www.brunet-conseil-et-audit.example/missions ---
## Missions

- Tenue et révision comptable
- Bilans et liasses fiscales
- Paie et social
- Conseil en gestion et prévisionnel');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('054e479f-5afa-4c7d-8118-275b941e658f', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-20', 'Picard Gestion', 'picard-gestion.example', 'https://www.picard-gestion.example', '01 58 55 42 17', '77380', 'Combs-la-Ville', '000000020', 'Aurélie', 'Masson', 'aurelie.masson@picard-gestion.example', 'scrape', null, 0, null, now() - interval '119 hours', now() - interval '98 hours' - interval '22 minutes');
insert into analyses (prospect_id, markdown_source) values ('054e479f-5afa-4c7d-8118-275b941e658f', '--- PAGE : https://www.picard-gestion.example/ ---
# Picard Gestion

Expertise comptable à Combs-la-Ville depuis 1999.

## E-commerce

Avec nous, vos ventes Shopify ou WooCommerce sont intégrées automatiquement dans votre comptabilité, et votre TVA intracommunautaire est suivie.

--- PAGE : https://www.picard-gestion.example/missions ---
## Missions

- Tenue et révision comptable
- Bilans et liasses fiscales
- Paie et social
- Conseil en gestion et prévisionnel');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('db3088d0-f5a4-4a33-b6e4-d1a6adc3c7a9', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-21', 'Compta Savigny Guérin', 'compta-savigny-guerin.example', 'https://www.compta-savigny-guerin.example', '01 67 39 51 51', '77176', 'Savigny-le-Temple', '000000021', 'Nathalie', 'Caron', null, 'identifie', null, 0, null, now() - interval '128 hours', now() - interval '34 hours' - interval '5 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('f8e1c7f6-24da-4f77-94d1-fff0e5b9a505', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-22', 'Renaud & Associés', 'renaud-associes.example', 'https://www.renaud-associes.example', '01 43 50 78 58', '77100', 'Meaux', '000000022', 'Karine', 'Dumont', null, 'identifie', null, 0, null, now() - interval '100 hours', now() - interval '64 hours' - interval '18 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('b0e49c98-f9ff-4b3f-8bc0-3fda77eb289a', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-23', 'Aubert Conseil et Audit', 'aubert-conseil-et-audit.example', 'https://www.aubert-conseil-et-audit.example', '01 73 87 30 92', '77120', 'Coulommiers', '000000023', 'Isabelle', 'Morel', null, 'identifie', null, 0, null, now() - interval '61 hours', now() - interval '49 hours' - interval '50 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('813a5bc5-1beb-4561-9675-bbf3ab3912f6', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-24', 'Atelier comptable Marchal', 'atelier-comptable-marchal.example', 'https://www.atelier-comptable-marchal.example', '01 77 41 85 21', '77330', 'Ozoir-la-Ferrière', '000000024', 'Stéphane', 'Morel', null, 'identifie', null, 1, 'Firecrawl : délai dépassé (fictif)', now() - interval '132 hours', now() - interval '18 hours' - interval '1 minutes');
insert into evenements (prospect_id, workflow, niveau, message, created_at) values ('813a5bc5-1beb-4561-9675-bbf3ab3912f6', 'WF-04', 'erreur', 'Firecrawl : délai dépassé (fictif)', now() - interval '18 hours');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('f02cfb6b-58c0-47f0-9c8b-6bf28df04d83', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-25', 'Perrin & Associés', 'perrin-associes.example', 'https://www.perrin-associes.example', '01 42 39 31 40', '93000', 'Bobigny', null, null, null, null, 'nouveau', null, 0, null, now() - interval '5 hours', now() - interval '4 hours' - interval '17 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('a39c397a-ceb1-4057-9a48-77eddd9d760a', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-26', 'Atelier comptable Caron', 'atelier-comptable-caron.example', 'https://www.atelier-comptable-caron.example', '01 65 86 63 38', '94000', 'Créteil', null, null, null, null, 'nouveau', null, 0, null, now() - interval '71 hours', now() - interval '35 hours' - interval '33 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('6a5377bf-8a1c-43fe-b207-823a0d308d09', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-27', 'Atelier comptable Huet', 'atelier-comptable-huet.example', 'https://www.atelier-comptable-huet.example', '01 78 96 14 97', '77000', 'Melun', null, null, null, null, 'nouveau', null, 0, null, now() - interval '101 hours', now() - interval '79 hours' - interval '13 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('4c437b27-fdfe-4f37-b351-a3321fd10b72', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-28', 'Cabinet Rey', 'cabinet-rey.example', 'https://www.cabinet-rey.example', '01 76 20 97 16', '77160', 'Provins', '000000028', 'Céline', 'Rey', 'celine.rey@cabinet-rey.example', 'valide', null, 0, null, now() - interval '138 hours', now() - interval '24 hours' - interval '6 minutes');
insert into analyses (prospect_id, markdown_source, pertinent, activite, opportunite, citation, citation_verifiee, confiance, modele, prompt_version, tokens_entree, tokens_sortie) values ('4c437b27-fdfe-4f37-b351-a3321fd10b72', '--- PAGE : https://www.cabinet-rey.example/ ---
# Cabinet Rey

Expertise comptable à Provins depuis 1994.

## Notre approche

Nous savons que certaines PME clientes produisent encore leurs factures sur tableur. Nous les accompagnons vers des outils plus sûrs, à leur rythme.

--- PAGE : https://www.cabinet-rey.example/missions ---
## Missions

- Tenue et révision comptable
- Bilans et liasses fiscales
- Paie et social
- Conseil en gestion et prévisionnel', true, 'Expertise comptable et paie pour PME industrielles et de négoce.', 'Des clients émettent leurs factures depuis un ERP ou un tableur maison.', 'certaines PME clientes produisent encore leurs factures sur tableur', true, 'moyenne', 'claude-haiku-5-5', 'analyse_v1', 5408, 578);
insert into messages (prospect_id, objet, corps, prompt_version, decision, decide_at, envoye_at) values ('4c437b27-fdfe-4f37-b351-a3321fd10b72', 'facturation de vos clients PME', 'Bonjour Céline,

J''ai lu sur votre site : « Certaines PME clientes produisent encore leurs factures sur tableur ». Je développe des raccordements entre les outils de facturation existants et les plateformes agréées, pour que vos clients n''aient pas à changer de logiciel avant 2026. J''aimerais savoir si certains d''entre eux facturent depuis un outil difficile à remplacer. Une démonstration sur un export anonymisé est possible, et vous restez leur conseil sur le volet fiscal. Pourriez-vous m''accorder quinze minutes d''échange ?

Alex Durand
Développeur, raccordement à la facture électronique
https://alex-durand.example

Vos coordonnées professionnelles proviennent de sources publiques
(fiche Google, annuaire des entreprises, site de votre société).
Pour ne plus recevoir de message de ma part, répondez « stop ».', 'redaction_v1', 'valide', now() - interval '24 hours', null);
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('8e225223-f682-458a-a88e-de08a7e30796', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-29', 'Cabinet Perrin', 'cabinet-perrin.example', 'https://www.cabinet-perrin.example', '01 73 92 88 36', '77340', 'Pontault-Combault', '000000029', 'Sandrine', 'Picard', 'sandrine.picard@cabinet-perrin.example', 'valide', null, 0, null, now() - interval '22 hours', now() - interval '18 hours' - interval '7 minutes');
insert into analyses (prospect_id, markdown_source, pertinent, activite, opportunite, citation, citation_verifiee, confiance, modele, prompt_version, tokens_entree, tokens_sortie) values ('8e225223-f682-458a-a88e-de08a7e30796', '--- PAGE : https://www.cabinet-perrin.example/ ---
# Cabinet Perrin

Expertise comptable à Pontault-Combault depuis 1999.

## Nos clients

Nous accompagnons de nombreux commerçants qui vendent en ligne et facturent depuis leur boutique. Nous prenons en charge leur TVA, leurs déclarations et leur bilan annuel.

--- PAGE : https://www.cabinet-perrin.example/missions ---
## Missions

- Tenue et révision comptable
- Bilans et liasses fiscales
- Paie et social
- Conseil en gestion et prévisionnel', true, 'Cabinet qui accompagne commerçants, artisans et PME de l''est francilien, de la tenue au bilan.', 'Une partie des clients vend en ligne et exporte ses factures depuis sa boutique.', 'Nous accompagnons de nombreux commerçants qui vendent en ligne et facturent depuis leur boutique', true, 'moyenne', 'claude-haiku-5-5', 'analyse_v1', 5998, 453);
insert into messages (prospect_id, objet, corps, prompt_version, decision, decide_at, envoye_at) values ('8e225223-f682-458a-a88e-de08a7e30796', 'outils de facturation de vos clients', 'Bonjour Sandrine,

J''ai lu sur votre site : « Nous accompagnons de nombreux commerçants qui vendent en ligne et facturent depuis leur boutique ». Je développe des raccordements entre les outils de facturation existants et les plateformes agréées, pour que vos clients n''aient pas à changer de logiciel avant 2026. J''aimerais savoir si certains d''entre eux facturent depuis un outil difficile à remplacer. Une démonstration sur un export anonymisé est possible, et vous restez leur conseil sur le volet fiscal. Pourriez-vous m''accorder quinze minutes d''échange ?

Alex Durand
Développeur, raccordement à la facture électronique
https://alex-durand.example

Vos coordonnées professionnelles proviennent de sources publiques
(fiche Google, annuaire des entreprises, site de votre société).
Pour ne plus recevoir de message de ma part, répondez « stop ».', 'redaction_v1', 'valide', now() - interval '18 hours', null);
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('c77f746a-aece-4e84-80b1-1289c876cbe7', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-30', 'Delorme & Associés', 'delorme-associes.example', 'https://www.delorme-associes.example', '01 61 46 73 62', '77500', 'Chelles', '000000030', 'Thomas', 'Perrin', 'thomas.perrin@delorme-associes.example', 'envoye', null, 0, null, now() - interval '67 hours', now() - interval '1 hours' - interval '32 minutes');
insert into analyses (prospect_id, markdown_source, pertinent, activite, opportunite, citation, citation_verifiee, confiance, modele, prompt_version, tokens_entree, tokens_sortie) values ('c77f746a-aece-4e84-80b1-1289c876cbe7', '--- PAGE : https://www.delorme-associes.example/ ---
# Delorme & Associés

Expertise comptable à Chelles depuis 2016.

## E-commerce

Avec nous, vos ventes Shopify ou WooCommerce sont intégrées automatiquement dans votre comptabilité, et votre TVA intracommunautaire est suivie.

--- PAGE : https://www.delorme-associes.example/missions ---
## Missions

- Tenue et révision comptable
- Bilans et liasses fiscales
- Paie et social
- Conseil en gestion et prévisionnel', true, 'Cabinet qui suit des e-commerçants et des créateurs de boutiques en ligne.', 'Les ventes passent par Shopify ou WooCommerce, dont les factures devront rejoindre une plateforme agréée.', 'vos ventes Shopify ou WooCommerce sont intégrées automatiquement dans votre comptabilité', true, 'haute', 'claude-haiku-5-5', 'analyse_v1', 6406, 625);
insert into messages (prospect_id, objet, corps, prompt_version, decision, decide_at, envoye_at) values ('c77f746a-aece-4e84-80b1-1289c876cbe7', 'facturation de vos clients PME', 'Bonjour Thomas,

J''ai lu sur votre site : « Vos ventes Shopify ou WooCommerce sont intégrées automatiquement dans votre comptabilité ». Je suis développeur et je relie l''outil où naissent les factures à une plateforme agréée, sans changer leurs habitudes. Certains de vos clients PME facturent-ils depuis un outil qu''un logiciel de facturation standard ne remplacera pas ? Je peux vous montrer le principe sur un export anonymisé. Le cabinet reste votre conseil sur la partie fiscale. Auriez-vous quinze minutes cette semaine ou la suivante ?

Alex Durand
Développeur, raccordement à la facture électronique
https://alex-durand.example

Vos coordonnées professionnelles proviennent de sources publiques
(fiche Google, annuaire des entreprises, site de votre société).
Pour ne plus recevoir de message de ma part, répondez « stop ».', 'redaction_v1', 'valide', now() - interval '1 hours', now() - interval '1 hours');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('6b7a58e2-4aa3-44d0-983c-d5500a0189bf', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-31', 'Fiduciaire Noël', 'fiduciaire-noel.example', 'https://www.fiduciaire-noel.example', '01 41 65 74 18', '78000', 'Versailles', null, null, null, null, 'ecarte', 'hors_zone', 0, null, now() - interval '14 hours', now() - interval '9 hours' - interval '29 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('4ca982d1-4ccc-4197-bc05-abbca2010616', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-32', 'Sauvage & Associés', 'sauvage-associes.example', 'https://www.sauvage-associes.example', '01 55 15 23 62', '91000', 'Évry-Courcouronnes', null, null, null, null, 'ecarte', 'hors_zone', 0, null, now() - interval '10 hours', now() - interval '2 hours' - interval '49 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('3afb65ba-6f17-46d4-8817-9b4b4391ef93', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-33', 'Guérin Conseil et Audit', 'guerin-conseil-et-audit.example', 'https://www.guerin-conseil-et-audit.example', '01 75 50 17 38', '91000', 'Évry-Courcouronnes', null, null, null, null, 'ecarte', 'hors_zone', 0, null, now() - interval '89 hours', now() - interval '15 hours' - interval '38 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('ecd48334-dece-48cc-ad3a-6af7b4622cad', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-34', 'Atelier comptable Schmitt', 'atelier-comptable-schmitt.example', 'https://www.atelier-comptable-schmitt.example', '01 74 66 71 96', '78000', 'Versailles', null, null, null, null, 'ecarte', 'hors_zone', 0, null, now() - interval '77 hours', now() - interval '41 hours' - interval '42 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('8e4b13ba-f2ae-4c48-93eb-754212b81d5d', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-35', 'Barbier Expertise Comptable', 'barbier-expertise-comptable.example', 'https://www.barbier-expertise-comptable.example', '01 42 85 57 50', '75011', 'Paris', null, null, null, null, 'ecarte', 'hors_zone', 0, null, now() - interval '4 hours', now() - interval '1 hours' - interval '19 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('f47643d1-05c9-4e43-a0a3-45ceaf899c16', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-36', 'Brunet & Associés', 'brunet-associes.example', 'https://www.brunet-associes.example', '01 43 35 32 33', '75012', 'Paris', null, null, null, null, 'ecarte', 'hors_zone', 0, null, now() - interval '6 hours', now() - interval '4 hours' - interval '34 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('d0a2d045-093a-43c9-a327-246d15718dc3', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-37', 'Cabinet Fabre', 'cabinet-fabre.example', 'https://www.cabinet-fabre.example', '01 60 29 31 98', '75011', 'Paris', null, null, null, null, 'ecarte', 'hors_zone', 0, null, now() - interval '18 hours', now() - interval '9 hours' - interval '24 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('95c44c8f-d07b-4d8c-b7d3-c06bf6e797fd', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-38', 'Gauthier Conseil et Audit', 'gauthier-conseil-et-audit.example', 'https://www.gauthier-conseil-et-audit.example', '01 42 97 22 82', '91000', 'Évry-Courcouronnes', null, null, null, null, 'ecarte', 'hors_zone', 0, null, now() - interval '45 hours', now() - interval '25 hours' - interval '39 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('9e404993-1f82-49c4-83d5-f460ebb0a609', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-39', 'Tessier & Associés', 'tessier-associes.example', 'https://www.tessier-associes.example', '01 74 24 45 57', '75011', 'Paris', null, null, null, null, 'ecarte', 'hors_zone', 0, null, now() - interval '102 hours', now() - interval '94 hours' - interval '44 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('663d0957-3e96-467f-b9f0-44ea54680066', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-40', 'Compta Versailles Mallet', 'compta-versailles-mallet.example', 'https://www.compta-versailles-mallet.example', '01 52 97 85 80', '78000', 'Versailles', null, null, null, null, 'ecarte', 'hors_zone', 0, null, now() - interval '111 hours', now() - interval '81 hours' - interval '1 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('6e0c2521-a8a1-40a5-9bb4-81fea6a4a0da', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-41', 'Garnier & Associés', 'garnier-associes.example', 'https://www.garnier-associes.example', '01 66 32 25 48', '91000', 'Évry-Courcouronnes', null, null, null, null, 'ecarte', 'hors_zone', 0, null, now() - interval '140 hours', now() - interval '124 hours' - interval '3 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('a3a63e9b-73c2-401f-b938-e7c042b64a40', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-42', 'Charpentier Expertise Comptable', 'charpentier-expertise-comptable.example', 'https://www.charpentier-expertise-comptable.example', '01 49 68 29 67', '75011', 'Paris', null, null, null, null, 'ecarte', 'hors_zone', 0, null, now() - interval '39 hours', now() - interval '9 hours' - interval '9 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('5366f1ea-7c08-4a71-b943-c85a96d4014f', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-43', 'Guérin Gestion', 'guerin-gestion.example', 'https://www.guerin-gestion.example', '01 41 95 96 87', '77330', 'Ozoir-la-Ferrière', null, null, null, null, 'ecarte', 'siren_introuvable', 0, null, now() - interval '38 hours', now() - interval '3 hours' - interval '21 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('9d98f624-648d-4e6c-a1fe-f6e10651eeb5', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-44', 'Royer Gestion', 'royer-gestion.example', 'https://www.royer-gestion.example', '01 47 88 15 98', '77120', 'Coulommiers', null, null, null, null, 'ecarte', 'siren_introuvable', 0, null, now() - interval '97 hours', now() - interval '17 hours' - interval '54 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('2fe7fad2-3af8-4364-bfca-97b276875bda', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-45', 'Compta Noisy Morel', 'compta-noisy-morel.example', 'https://www.compta-noisy-morel.example', '01 40 31 17 64', '93160', 'Noisy-le-Grand', null, null, null, null, 'ecarte', 'siren_introuvable', 0, null, now() - interval '76 hours', now() - interval '24 hours' - interval '23 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('a107f116-f9ef-42e2-8a13-ffb51682658d', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-46', 'Fiduciaire Poulain', 'fiduciaire-poulain.example', 'https://www.fiduciaire-poulain.example', '01 49 98 14 78', '77380', 'Combs-la-Ville', null, null, null, null, 'ecarte', 'siren_introuvable', 0, null, now() - interval '86 hours', now() - interval '68 hours' - interval '47 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('bf9f7403-9592-47d3-a2cc-2ea17ea7ec02', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-47', 'Fiduciaire Carpentier', 'fiduciaire-carpentier.example', 'https://www.fiduciaire-carpentier.example', '01 46 25 75 12', '94000', 'Créteil', null, null, null, null, 'ecarte', 'siren_introuvable', 0, null, now() - interval '17 hours', now() - interval '0 hours' - interval '51 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('1b2f5962-a16c-4873-ac7b-26c65243387a', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-48', 'Dumont Conseil et Audit', 'dumont-conseil-et-audit.example', 'https://www.dumont-conseil-et-audit.example', '01 52 51 52 79', '93100', 'Montreuil', null, null, null, null, 'ecarte', 'siren_introuvable', 0, null, now() - interval '17 hours', now() - interval '16 hours' - interval '34 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('7df7992a-6077-47c9-bd6e-5974f4037129', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-49', 'Cabinet Carpentier', 'cabinet-carpentier.example', 'https://www.cabinet-carpentier.example', '01 67 10 16 30', '77200', 'Torcy', null, null, null, null, 'ecarte', 'siren_introuvable', 0, null, now() - interval '105 hours', now() - interval '83 hours' - interval '48 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('ad5eb210-2bc2-4b5e-9ffd-23234bac0055', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-50', 'Cabinet Leclerc', 'cabinet-leclerc.example', 'https://www.cabinet-leclerc.example', '01 56 76 79 35', '77000', 'Melun', null, null, null, null, 'ecarte', 'siren_introuvable', 0, null, now() - interval '61 hours', now() - interval '18 hours' - interval '42 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('435f0cc9-722a-44f7-9181-4bf4fda37179', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-51', 'Compta Savigny Renaud', 'compta-savigny-renaud.example', 'https://www.compta-savigny-renaud.example', '01 44 43 24 64', '77176', 'Savigny-le-Temple', null, null, null, null, 'ecarte', 'siren_introuvable', 0, null, now() - interval '113 hours', now() - interval '93 hours' - interval '36 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('a7cb5fb2-a9fc-4a52-8623-c6813897e74a', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-52', 'Compta Lagny Gauthier', 'compta-lagny-gauthier.example', 'https://www.compta-lagny-gauthier.example', '01 52 51 15 31', '77400', 'Lagny-sur-Marne', null, null, null, null, 'ecarte', 'siren_introuvable', 0, null, now() - interval '87 hours', now() - interval '9 hours' - interval '41 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('d9ff6fff-b8e3-463b-a93d-ca18286be9d9', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-53', 'Delorme Expertise Comptable', 'delorme-expertise-comptable.example', 'https://www.delorme-expertise-comptable.example', '01 59 33 56 49', '77100', 'Meaux', null, null, null, null, 'ecarte', 'siren_introuvable', 0, null, now() - interval '43 hours', now() - interval '5 hours' - interval '10 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('76edc4f5-f9ef-4da5-b29c-4e790ff59311', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-54', 'Cabinet Garnier', 'cabinet-garnier.example', 'https://www.cabinet-garnier.example', '01 59 45 92 89', '77380', 'Combs-la-Ville', null, null, null, null, 'ecarte', 'siren_introuvable', 0, null, now() - interval '77 hours', now() - interval '65 hours' - interval '56 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('73b37199-111c-4cc9-9594-370af1306c2f', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-55', 'Cabinet Royer', 'cabinet-royer.example', 'https://www.cabinet-royer.example', '01 70 34 59 49', '77000', 'Melun', null, null, null, null, 'ecarte', 'siren_introuvable', 0, null, now() - interval '93 hours', now() - interval '93 hours' - interval '27 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('fdc05a1c-e2ef-433e-86cd-ac5416ce0bca', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-56', 'Poulain Conseil et Audit', 'poulain-conseil-et-audit.example', 'https://www.poulain-conseil-et-audit.example', '01 55 94 43 43', '77176', 'Savigny-le-Temple', null, null, null, null, 'ecarte', 'siren_introuvable', 0, null, now() - interval '75 hours', now() - interval '42 hours' - interval '16 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('dbcd95b7-ac59-4df7-8c40-467873db0db4', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-57', 'Tessier Conseil et Audit', 'tessier-conseil-et-audit.example', 'https://www.tessier-conseil-et-audit.example', '01 52 98 58 32', '93100', 'Montreuil', '000000057', 'Christophe', 'Garnier', null, 'ecarte', 'email_introuvable', 0, null, now() - interval '65 hours', now() - interval '8 hours' - interval '36 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('157831ab-aada-40ee-8cb2-abff226449c8', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-58', 'Atelier comptable Barbier', 'atelier-comptable-barbier.example', 'https://www.atelier-comptable-barbier.example', '01 41 96 46 70', '77680', 'Roissy-en-Brie', '000000058', 'Vincent', 'Gauthier', null, 'ecarte', 'email_introuvable', 0, null, now() - interval '11 hours', now() - interval '10 hours' - interval '59 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('5a7b452c-7495-429c-8d25-ec55441a91fd', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-59', 'Morel Gestion', 'morel-gestion.example', 'https://www.morel-gestion.example', '01 73 61 74 93', '77340', 'Pontault-Combault', '000000059', 'Pierre', 'Gauthier', null, 'ecarte', 'email_introuvable', 0, null, now() - interval '132 hours', now() - interval '49 hours' - interval '52 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('911d4bf2-a16c-468a-a060-165b49fed3dc', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-60', 'Royer Conseil et Audit', 'royer-conseil-et-audit.example', 'https://www.royer-conseil-et-audit.example', '01 48 44 73 94', '94300', 'Vincennes', '000000060', 'Nathalie', 'Vasseur', null, 'ecarte', 'email_introuvable', 0, null, now() - interval '139 hours', now() - interval '53 hours' - interval '40 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('fa556476-c930-4b90-a0b7-16372e0f4608', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-61', 'Compta Chelles Lebrun', 'compta-chelles-lebrun.example', 'https://www.compta-chelles-lebrun.example', '01 52 64 60 90', '77500', 'Chelles', '000000061', 'Stéphane', 'Hamon', null, 'ecarte', 'email_introuvable', 0, null, now() - interval '34 hours', now() - interval '15 hours' - interval '11 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('d4bb2053-567c-436f-8e9a-e353d0baad73', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-62', 'Compta Fontainebleau Aubert', 'compta-fontainebleau-aubert.example', 'https://www.compta-fontainebleau-aubert.example', '01 72 90 55 80', '77300', 'Fontainebleau', '000000062', 'Stéphane', 'Caron', null, 'ecarte', 'email_introuvable', 0, null, now() - interval '121 hours', now() - interval '66 hours' - interval '25 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('bac39515-4a57-4251-af97-4013572f3532', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-63', 'Besnard Expertise Comptable', 'besnard-expertise-comptable.example', 'https://www.besnard-expertise-comptable.example', '01 68 75 24 29', '77300', 'Fontainebleau', '000000063', 'Christophe', 'Rolland', null, 'ecarte', 'email_introuvable', 0, null, now() - interval '73 hours', now() - interval '0 hours' - interval '22 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('749b0f84-2b71-42fd-b341-b5c30c24fd9f', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-64', 'Fiduciaire Tessier', 'fiduciaire-tessier.example', 'https://www.fiduciaire-tessier.example', '01 40 22 43 24', '77300', 'Fontainebleau', '000000064', 'Claire', 'Picard', null, 'ecarte', 'email_introuvable', 0, null, now() - interval '43 hours', now() - interval '24 hours' - interval '56 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('db5df15c-a47e-4309-b519-9ac50e61ab20', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-65', 'Collin Gestion', 'collin-gestion.example', 'https://www.collin-gestion.example', '01 74 26 28 18', '77300', 'Fontainebleau', '000000065', 'Stéphane', 'Lemaire', null, 'ecarte', 'email_introuvable', 0, null, now() - interval '35 hours', now() - interval '30 hours' - interval '9 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('34009c62-ee2b-463e-9d77-f73b46a2c26e', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-66', 'Compta Montreuil Schmitt', 'compta-montreuil-schmitt.example', 'https://www.compta-montreuil-schmitt.example', '01 52 79 64 46', '93100', 'Montreuil', '000000066', 'Julien', 'Paris', null, 'ecarte', 'email_introuvable', 0, null, now() - interval '119 hours', now() - interval '59 hours' - interval '47 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('37e29ed1-84f1-4fda-8475-e78996ab8d2b', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-67', 'Barbier Gestion', 'barbier-gestion.example', 'https://www.barbier-gestion.example', '01 75 21 96 63', '77600', 'Bussy-Saint-Georges', '000000067', 'Marc', 'Lemaire', null, 'ecarte', 'email_introuvable', 0, null, now() - interval '56 hours', now() - interval '53 hours' - interval '42 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('529c2414-42b2-4890-9871-2325d5d48e68', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-68', 'Compta Meaux Renaud', 'compta-meaux-renaud.example', 'https://www.compta-meaux-renaud.example', '01 64 37 41 44', '77100', 'Meaux', '000000068', 'Sophie', 'Renaud', null, 'ecarte', 'email_introuvable', 0, null, now() - interval '33 hours', now() - interval '22 hours' - interval '24 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('2b09f99c-7183-4537-91be-f19cd3765b12', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-69', 'Fiduciaire Sauvage', 'fiduciaire-sauvage.example', 'https://www.fiduciaire-sauvage.example', '01 74 52 60 69', '94000', 'Créteil', '000000069', 'Thomas', 'Masson', null, 'ecarte', 'email_introuvable', 0, null, now() - interval '134 hours', now() - interval '129 hours' - interval '16 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('b03de441-e771-41ca-831c-9e467e210d34', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-70', 'Cabinet Masson', 'cabinet-masson.example', 'https://www.cabinet-masson.example', '01 64 45 19 46', '77176', 'Savigny-le-Temple', '000000070', 'Delphine', 'Barbier', null, 'ecarte', 'email_introuvable', 0, null, now() - interval '5 hours', now() - interval '2 hours' - interval '34 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('5dcbb47c-c0f4-42b3-a071-91d6a2bbae25', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-71', 'Cabinet Guérin', 'cabinet-guerin.example', 'https://www.cabinet-guerin.example', '01 78 79 31 50', '77170', 'Brie-Comte-Robert', '000000071', 'Delphine', 'Paris', null, 'ecarte', 'email_introuvable', 0, null, now() - interval '91 hours', now() - interval '8 hours' - interval '56 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('4397950d-e589-460e-84ca-182eb8be12d7', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-72', 'Atelier comptable Paris', 'atelier-comptable-paris.example', 'https://www.atelier-comptable-paris.example', '01 55 11 18 42', '77330', 'Ozoir-la-Ferrière', '000000072', 'Pierre', 'Vasseur', null, 'ecarte', 'email_introuvable', 0, null, now() - interval '6 hours', now() - interval '0 hours' - interval '53 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('33ae8a3b-c2a9-44e8-80a4-c69f952c0480', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-73', 'Carpentier & Associés', 'carpentier-associes.example', 'https://www.carpentier-associes.example', '01 55 78 62 57', '77680', 'Roissy-en-Brie', '000000073', 'Nathalie', 'Leclerc', null, 'ecarte', 'email_introuvable', 0, null, now() - interval '19 hours', now() - interval '6 hours' - interval '18 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('2dedc643-d92d-4eee-9ebb-5dab709c0504', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-74', 'Tessier Expertise Comptable', 'tessier-expertise-comptable.example', 'https://www.tessier-expertise-comptable.example', '01 42 85 78 28', '77400', 'Lagny-sur-Marne', '000000074', null, null, null, 'ecarte', 'dirigeant_personne_morale', 0, null, now() - interval '89 hours', now() - interval '48 hours' - interval '55 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('b95cf761-6278-4a43-a3e4-d69c95d10333', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-75', 'Fiduciaire Renaud', 'fiduciaire-renaud.example', 'https://www.fiduciaire-renaud.example', '01 48 35 29 65', '77120', 'Coulommiers', '000000075', null, null, null, 'ecarte', 'dirigeant_personne_morale', 0, null, now() - interval '126 hours', now() - interval '91 hours' - interval '15 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('b91acba0-b742-420a-ad9f-e6f132bcfcd3', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-76', 'Cabinet Lemaire', 'cabinet-lemaire.example', 'https://www.cabinet-lemaire.example', '01 56 90 73 82', '94300', 'Vincennes', '000000076', null, null, null, 'ecarte', 'dirigeant_personne_morale', 0, null, now() - interval '131 hours', now() - interval '39 hours' - interval '50 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('5e15fd72-d245-4310-b13f-815d5bcc1307', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-77', 'Paris & Associés', 'paris-associes.example', 'https://www.paris-associes.example', '01 49 27 63 14', '77500', 'Chelles', '000000077', null, null, null, 'ecarte', 'dirigeant_personne_morale', 0, null, now() - interval '96 hours', now() - interval '3 hours' - interval '22 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('89f02857-88fe-4591-81b3-cb8c2210079c', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-78', 'Compta Savigny Aubert', 'compta-savigny-aubert.example', 'https://www.compta-savigny-aubert.example', '01 59 31 54 87', '77176', 'Savigny-le-Temple', '000000078', null, null, null, 'ecarte', 'dirigeant_personne_morale', 0, null, now() - interval '38 hours', now() - interval '6 hours' - interval '3 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('202101ea-2e5f-4423-a256-d36abc9f1f09', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-79', 'Besnard & Associés', 'besnard-associes.example', 'https://www.besnard-associes.example', '01 62 96 56 49', '94100', 'Saint-Maur-des-Fossés', '000000079', 'Vincent', 'Lebrun', null, 'ecarte', 'doublon_siren', 0, null, now() - interval '135 hours', now() - interval '53 hours' - interval '26 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('4d8d3795-33ab-46d6-aa97-f820c0fd206a', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-80', 'Vasseur Gestion', 'vasseur-gestion.example', 'https://www.vasseur-gestion.example', '01 73 52 60 84', '77000', 'Melun', '000000080', 'Isabelle', 'Dumont', null, 'ecarte', 'doublon_siren', 0, null, now() - interval '96 hours', now() - interval '4 hours' - interval '3 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('4bef60f6-5ffd-454a-a55a-8b5968ba4e4f', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-81', 'Masson Expertise Comptable', 'masson-expertise-comptable.example', 'https://www.masson-expertise-comptable.example', '01 43 68 13 44', '77200', 'Torcy', '000000081', 'Julien', 'Marchal', null, 'ecarte', 'doublon_siren', 0, null, now() - interval '45 hours', now() - interval '30 hours' - interval '59 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('78e390d0-01df-47c8-8164-8892f7f25056', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-82', 'Compta Meaux Vasseur', 'compta-meaux-vasseur.example', 'https://www.compta-meaux-vasseur.example', '01 78 38 43 39', '77100', 'Meaux', '000000082', 'Olivier', 'Collin', 'olivier.collin@compta-meaux-vasseur.example', 'ecarte', 'contenu_insuffisant', 0, null, now() - interval '59 hours', now() - interval '26 hours' - interval '52 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('4e2ffdbd-e3b1-4199-80bd-a573006af284', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-83', 'Fiduciaire Picard', 'fiduciaire-picard.example', 'https://www.fiduciaire-picard.example', '01 76 51 32 57', '77120', 'Coulommiers', '000000083', 'Pierre', 'Royer', 'pierre.royer@fiduciaire-picard.example', 'ecarte', 'contenu_insuffisant', 0, null, now() - interval '40 hours', now() - interval '1 hours' - interval '16 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('d45c5722-031e-4150-b91e-1fb09712cc39', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-84', 'Poulain & Associés', 'poulain-associes.example', 'https://www.poulain-associes.example', '01 48 52 72 75', '77500', 'Chelles', '000000084', 'Pierre', 'Rey', 'pierre.rey@poulain-associes.example', 'ecarte', 'contenu_insuffisant', 0, null, now() - interval '26 hours', now() - interval '8 hours' - interval '33 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('062bd72a-8689-40db-8663-063468b8a0a3', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-85', 'Hamon Gestion', 'hamon-gestion.example', 'https://www.hamon-gestion.example', '01 46 44 24 64', '93000', 'Bobigny', '000000085', 'Céline', 'Poulain', 'celine.poulain@hamon-gestion.example', 'ecarte', 'contenu_insuffisant', 0, null, now() - interval '118 hours', now() - interval '64 hours' - interval '58 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('1e7bb5d6-5228-425e-a8f6-5eafb105360c', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-86', 'Carpentier Conseil et Audit', 'carpentier-conseil-et-audit.example', 'https://www.carpentier-conseil-et-audit.example', '01 72 78 46 80', '77170', 'Brie-Comte-Robert', '000000086', 'Thomas', 'Hamon', 'thomas.hamon@carpentier-conseil-et-audit.example', 'ecarte', 'site_inaccessible', 0, null, now() - interval '126 hours', now() - interval '7 hours' - interval '3 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('5b62b538-b389-400e-89a7-ef41599dc1c1', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-87', 'Picard & Associés', 'picard-associes.example', 'https://www.picard-associes.example', '01 53 81 19 45', '77100', 'Meaux', '000000087', 'Pierre', 'Brunet', 'pierre.brunet@picard-associes.example', 'ecarte', 'site_inaccessible', 0, null, now() - interval '74 hours', now() - interval '8 hours' - interval '52 minutes');
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('763010a5-c745-446f-8d71-2034eecd4e55', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-88', 'Atelier comptable Delorme', 'atelier-comptable-delorme.example', 'https://www.atelier-comptable-delorme.example', '01 76 45 90 44', '77300', 'Fontainebleau', '000000088', 'Delphine', 'Besnard', 'delphine.besnard@atelier-comptable-delorme.example', 'ecarte', 'hors_cible', 0, null, now() - interval '72 hours', now() - interval '41 hours' - interval '9 minutes');
insert into analyses (prospect_id, markdown_source, pertinent, activite, opportunite, citation, citation_verifiee, confiance, modele, prompt_version, tokens_entree, tokens_sortie) values ('763010a5-c745-446f-8d71-2034eecd4e55', '--- PAGE : https://www.atelier-comptable-delorme.example/ ---
# Atelier comptable Delorme

Expertise comptable à Fontainebleau depuis 2011.

## Artisans et bâtiment

Depuis vingt ans, nos clients artisans du bâtiment éditent leurs devis et factures depuis leur logiciel métier ; nous récupérons chaque mois leurs exports.

--- PAGE : https://www.atelier-comptable-delorme.example/missions ---
## Missions

- Tenue et révision comptable
- Bilans et liasses fiscales
- Paie et social
- Conseil en gestion et prévisionnel', false, 'Cabinet tourné vers une clientèle de particuliers.', 'Aucune piste : peu de clients PME.', 'nos clients artisans du bâtiment éditent leurs devis et factures depuis leur logiciel métier', true, 'basse', 'claude-haiku-5-5', 'analyse_v1', 6852, 434);
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('f4b8f157-bb4c-4e2d-b918-e39ca42156af', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-89', 'Masson Gestion', 'masson-gestion.example', 'https://www.masson-gestion.example', '01 49 79 72 32', '93100', 'Montreuil', '000000089', 'Céline', 'Lebrun', 'celine.lebrun@masson-gestion.example', 'ecarte', 'hors_cible', 0, null, now() - interval '140 hours', now() - interval '114 hours' - interval '26 minutes');
insert into analyses (prospect_id, markdown_source, pertinent, activite, opportunite, citation, citation_verifiee, confiance, modele, prompt_version, tokens_entree, tokens_sortie) values ('f4b8f157-bb4c-4e2d-b918-e39ca42156af', '--- PAGE : https://www.masson-gestion.example/ ---
# Masson Gestion

Expertise comptable à Montreuil depuis 1997.

## Restauration

La plupart des restaurateurs que nous suivons facturent directement depuis leur logiciel de caisse. Nous les aidons à fiabiliser leurs clôtures.

--- PAGE : https://www.masson-gestion.example/missions ---
## Missions

- Tenue et révision comptable
- Bilans et liasses fiscales
- Paie et social
- Conseil en gestion et prévisionnel', false, 'Cabinet tourné vers une clientèle de particuliers.', 'Aucune piste : peu de clients PME.', 'les restaurateurs que nous suivons facturent directement depuis leur logiciel de caisse', true, 'basse', 'claude-haiku-5-5', 'analyse_v1', 6018, 737);
insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, derniere_erreur, created_at, updated_at) values ('35765ffe-a3d4-420d-aae8-9768aa1e0049', '1dcdabce-6082-405f-bef0-ffdfd62c9ad2', 'demo-90', 'Compta Ozoir Garnier', 'compta-ozoir-garnier.example', 'https://www.compta-ozoir-garnier.example', '01 45 88 14 92', '77330', 'Ozoir-la-Ferrière', '000000090', 'Émilie', 'Leclerc', 'emilie.leclerc@compta-ozoir-garnier.example', 'ecarte', 'controle_redaction', 0, null, now() - interval '52 hours', now() - interval '44 hours' - interval '28 minutes');
insert into analyses (prospect_id, markdown_source, pertinent, activite, opportunite, citation, citation_verifiee, confiance, modele, prompt_version, tokens_entree, tokens_sortie) values ('35765ffe-a3d4-420d-aae8-9768aa1e0049', '--- PAGE : https://www.compta-ozoir-garnier.example/ ---
# Compta Ozoir Garnier

Expertise comptable à Ozoir-la-Ferrière depuis 1985.

## Actualités

Réforme 2026 : nous préparons nos clients à la généralisation de la facture électronique et au choix de leur plateforme agréée.

--- PAGE : https://www.compta-ozoir-garnier.example/missions ---
## Missions

- Tenue et révision comptable
- Bilans et liasses fiscales
- Paie et social
- Conseil en gestion et prévisionnel', true, 'Cabinet orienté professions libérales et sociétés de services, avec une offre de conseil en gestion.', 'Le cabinet prépare déjà ses clients à la réforme de la facture électronique.', 'Nous préparons nos clients à la généralisation de la facture électronique', true, 'haute', 'claude-haiku-5-5', 'analyse_v1', 5307, 720);
insert into evenements (prospect_id, workflow, niveau, message, detail, created_at) values ('35765ffe-a3d4-420d-aae8-9768aa1e0049', 'WF-06', 'info', 'email écarté après deux essais', '{"controles_rates": ["objet de 7 mots (3 à 6 attendus)"]}', now() - interval '44 hours');
insert into evenements (workflow, niveau, message, detail, created_at) values ('WF-01', 'info', 'lot inséré', '{"recues": 10, "inserees": 7, "ecartees": 3}', now() - interval '130 hours');
insert into evenements (workflow, niveau, message, detail, created_at) values ('WF-02', 'info', 'lot identifié', '{"identifies": 6, "ecartes": 4}', now() - interval '100 hours');
insert into evenements (workflow, niveau, message, detail, created_at) values ('WF-03', 'alerte', 'crédits Dropcontact bas', '{"restants": 28}', now() - interval '60 hours');
insert into evenements (workflow, niveau, message, detail, created_at) values ('WF-05', 'info', 'lot analysé', '{"analyses": 10, "ecartes": 0, "inchanges": 0, "tokens_entree": 61240, "tokens_sortie": 5890}', now() - interval '28 hours');
insert into evenements (workflow, niveau, message, detail, created_at) values ('WF-05', 'info', 'lot analysé', '{"analyses": 8, "ecartes": 1, "inchanges": 0, "tokens_entree": 54058, "tokens_sortie": 5251}', now() - interval '27 hours');
insert into evenements (workflow, niveau, message, detail, created_at) values ('WF-06', 'info', 'lot rédigé', '{"brouillons": 10, "ecartes": 0, "inchanges": 0, "tokens_entree": 12010, "tokens_sortie": 2790}', now() - interval '3 hours');
insert into evenements (workflow, niveau, message, detail, created_at) values ('WF-06', 'info', 'lot rédigé', '{"brouillons": 7, "ecartes": 1, "inchanges": 0, "tokens_entree": 9958, "tokens_sortie": 2287}', now() - interval '2 hours');
commit;
