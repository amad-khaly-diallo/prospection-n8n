-- Première campagne (cahier des charges, section 0 et planning). À coller dans l'éditeur SQL de Supabase
-- après schema.sql. Ne crée rien si une campagne du même nom existe déjà.
insert into campagnes (nom, secteur, zone, requete_maps, offre, quota_jour)
select 'Experts-comptables 77 et est parisien', 'expert-comptable', 'Seine-et-Marne et est parisien',
       'expert-comptable',
       'Je relie l''outil où naissent les factures de vos clients PME à une plateforme agréée, sans changer leurs habitudes.',
       5
where not exists (select 1 from campagnes where nom = 'Experts-comptables 77 et est parisien');
