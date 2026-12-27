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

## Code ouvert, données privées

Ce dépôt public contient uniquement le code source et les tests. La collecte réelle, les relevés générés et le déploiement du tableau de bord personnel restent dans un environnement privé séparé. Le workflow public teste le code sans collecter ni publier de données. Aucun accès, jeton, mot de passe ou relevé réel n'est inclus.

Pour une installation personnelle indépendante : le Worker Cloudflare protège toutes les routes et les fichiers si `run_worker_first` est activé. Configurer `MARKET_BRIEF_PASSWORD` comme secret (au moins 24 caractères aléatoires), et au besoin `MARKET_BRIEF_USERNAME` (par défaut `reader`). Sans secret valide, toutes les requêtes sont refusées. Désactiver les URL de prévisualisation et ne jamais publier de données ou de secrets dans les commits, les logs ou les artefacts GitHub publics. L'accès aux sources payantes et l'utilisation des données restent soumis aux droits applicables.

Pour vérifier l'authentification sans données réelles : `python -m marketbrief.fixture` puis `node tests/gate.mjs`. Le service de production n'est pas connecté à ce dépôt public.

## Sources
- [Federal Reserve RSS](https://www.federalreserve.gov/feeds/feeds.htm), [ECB RSS](https://www.ecb.europa.eu/home/html/rss.en.html), [BIS RSS](https://www.bis.org/rss)
- BBC, Financial Times, MarketWatch, TechCrunch (flux publics ; titres/liens pour lecture personnelle).
- [FRED](https://fred.stlouisfed.org/), avec attribution par série aux producteurs (Fed, S&P Dow Jones Indices, ICE, Cboe). Les droits de redistribution varient : **ce site et son relevé sont destinés à un usage personnel**, ne pas les republier publiquement sans droits. Les données ne sont pas temps réel.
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
