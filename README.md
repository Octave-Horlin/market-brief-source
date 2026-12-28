# Market Brief
Veille personnelle de finance de marché. Un point rapide avant de commencer la journée : macro, taux, crédit, actions, devises, régulation, géopolitique et technologies.

## Fonctionnement
- Collecte de flux RSS publics, tri selon pertinence thématique/fraîcheur, regroupement des doublons proches, sources institutionnelles identifiées.
- Tableau de bord et huit informations prioritaires **au maximum**, sans compléter artificiellement les journées calmes. Filtres, recherche, liste de lecture locale et thème clair/sombre.
- Données différées FRED, dates de chaque observation et variation par rapport à la précédente observation publiée, en %/points de base/points configurés explicitement. Les indisponibilités sont visibles.
- Sources commerciales : titres et liens uniquement. Aucun accès forcé aux paywalls ni reprise de textes intégraux. Les descriptifs courts des institutions restent attribués. Les pistes de vigilance sont des angles de lecture, pas des prévisions.
- Synthèse et assistant génératifs **facultatifs**, désactivés tant qu'aucun compte d'inférence n'est configuré. Le mode gratuit sans modèle continue de fonctionner : sélection, points de vigilance et recherche locale. Ne pas interpréter la réponse du modèle comme une source primaire.

## Lancer en local
Python 3.12, aucune dépendance externe pour la collecte.
```bash
python -m unittest discover -s tests -v
python -m marketbrief.core web/data/latest.json
python -m http.server 8765 --directory web
```
Ouvrir http://localhost:8765. Le bouton Actualiser relit le dernier relevé disponible. Il n'exécute pas la collecte du serveur. Aucun service externe ne reçoit une question en mode local.

## Démonstration publique et collecte personnelle séparée

La [version publique](https://octave-horlin.github.io/market-brief-source/) utilise GitHub Pages et un collecteur indépendant alimenté exclusivement par des flux publics autorisés. Elle publie des titres et liens directs, avec attribution et sans textes d’articles, extraits, paramètres de suivi ni abonnements personnels. Le clic ouvre le site éditeur : ses propres conditions et abonnements s’appliquent.

La collecte personnelle, le Worker privé et ses secrets restent complètement séparés ; le workflow Pages n'y accède jamais. La démonstration publique ne requiert ni clé ni connexion, et la recherche et la liste de lecture restent locales au navigateur. Les chiffres DGS10, DGS2 et DEXUSEU sont des données publiques de la Réserve fédérale via FRED, datées et attribuées ; les autres indices sont des liens uniquement. MarketWatch et TechCrunch ne sont pas inclus dans le flux public, en attendant vérification des droits de rediffusion.

Mise à jour prévue matin et soir avec GitHub Actions. Pour préparer le site sans publier : `python -m marketbrief.public_demo public-site` puis `python -m http.server 8765 --directory public-site`.

Pour tester la règle de protection d'une installation personnelle : `python -m marketbrief.fixture` puis `node tests/gate.mjs`.

## Sources
- [Federal Reserve RSS](https://www.federalreserve.gov/feeds/feeds.htm), [ECB RSS](https://www.ecb.europa.eu/home/html/rss.en.html), [BIS RSS](https://www.bis.org/rss)
- BBC et Financial Times (flux RSS publics ; titres/liens attribués, projet public non commercial). MarketWatch et TechCrunch restent uniquement dans le collecteur personnel.
- [FRED](https://fred.stlouisfed.org/), avec attribution par série aux producteurs (Fed, S&P Dow Jones Indices, ICE, Cboe). Les droits de redistribution varient : la version publique ne republie que les séries DGS10, DGS2, DEXUSEU, identifiées Public Domain: Citation Requested. Les indices propriétaires restent des liens. Les données ne sont pas temps réel.
- [GitHub Actions — facturation](https://docs.github.com/en/billing/concepts/product-billing/github-actions), [Cloudflare Pages — limites](https://developers.cloudflare.com/pages/platform/limits/), [Workers AI — tarifs](https://developers.cloudflare.com/workers-ai/platform/pricing/).

## Qualité et limites
La sélection règle par règle est volontairement explicable et ne remplace pas un analyste. Un titre peut correspondre à plusieurs thèmes ; certains sujets contextuels restent non retenus. Les requêtes incomplètes ou indisponibles n'entraînent aucun chiffre inventé. Un jour sans article pertinent n'est pas assimilé à un jour sans mouvement de marché. Les notes génératives doivent être vérifiées sur les sources originales. Pas de conseil d'investissement.

## Vérifier l'interface et l'assistant
Après une collecte :
```bash
npm install
npm run test:worker
npm run test:dom
npx playwright install chromium
# Démarrer le serveur local dans un autre terminal
npm run test:ui
```
Le test d'assistant vérifie la logique avec un modèle simulé, pas l'inférence réelle. Le test navigateur couvre le format bureau et 390 px, les filtres, la recherche, la liste à lire, le tri, le thème, la réponse locale et une panne de collecte. Le vrai Safari iPhone et Android physique, l'inférence réelle et le déploiement planifié restent à vérifier après configuration.
