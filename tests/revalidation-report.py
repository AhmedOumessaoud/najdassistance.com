"""Write a dated local handoff from completed evidence, without inventing results."""
from pathlib import Path
import json,subprocess
root=Path(__file__).resolve().parents[1]
e=root/'docs/seo/evidence';run=e/'revalidation-2026-12-24'
def load(p):return json.loads(p.read_text(encoding='utf-8'))
current=load(run/'lighthouse-summary.json');previous=load(run/'previous-lighthouse-summary.json');initial=load(e/'preproduction-comparison.json')
assert len(current)==9 and all('error'not in r for r in current),'Incomplete Lighthouse series'
browser=load(e/'browser-revalidation-2026-12-24.json');build=load(run/'build-comparison.json');editorial=load(run/'editorial-diagnostics.json')
assert len(browser['results'])==80 and not browser['failures']
assert not any(r['violations'] for r in browser['accessibility'])
assert not build['changedFiles']
rows=[];comparison=[]
for row in current:
    old=next(r for r in previous if r['name']==row['name']);base=next(r for r in initial if r['name']==row['name'])
    rows.append(f"| {row['name']} | {base['beforePerformance']} | {old['scores']['performance']} | {row['scores']['performance']} | {row['lcpMs']/1000:.2f} s | {row['cls']:.4f} | {row['tbtMs']:.0f} ms |")
    old_environment=load(e/f"lighthouse-after-{row['name']}.json").get('environment',{})
    new_environment=load(run/f"lighthouse-after-{row['name']}.json").get('environment',{})
    comparison.append({'name':row['name'],'initialBeforeOptimization':base,'previousOptimized':old,'currentRevalidation':row,'previousEnvironment':old_environment,'currentEnvironment':new_environment,'publicRuntimeFilesChangedDuringRevalidation':0})
(run/'comparison.json').write_text(json.dumps(comparison,ensure_ascii=False,indent=2),encoding='utf-8')
mobile=[r['scores']['performance'] for r in current if r['profile']=='mobile'];desktop=[r['scores']['performance'] for r in current if r['profile']=='desktop']
targets=f"Objectif mobile ≥90 : {'atteint sur cette série' if min(mobile)>=90 else 'non atteint sur tous les passages'}. Objectif desktop ≥95 : {'atteint sur cette série' if min(desktop)>=95 else 'non atteint sur tous les passages'}."
status=subprocess.run(['git','status','--short'],cwd=root,capture_output=True,text=True).stdout
text=f'''# Najd Assistance — revalidation finale du 24 décembre 2026

Le rapport SEO-FINAL-REPORT.md a été lu intégralement. Il décrivait déjà des optimisations appliquées localement : AVIF/WebP, variantes responsives, sizes, priorité LCP, menus et navigation locale. Cette passe confirme la version existante ; elle ne réattribue pas ces améliorations à de nouvelles modifications. Les images n’ont pas été réencodées inutilement et aucun texte ni style visible n’a changé.

## Résultats nouvellement exécutés

- Build propre reproductible : 20 pages. Les {build['filesCompared']} fichiers de livraison de référence ont tous une empreinte identique. Aucun changement du HTML/CSS/JS/images publics pendant cette revalidation.
- `tests/seo.py` : 20 URL locales HTTP 200, 145 ressources, 346 liens de contact, 20 titres/descriptions uniques, canonical et hreflang cohérents, XML/robots/JSON-LD contrôlés, cinq chemins privés/inconnus en 404.
- `tests/article-release.py` : 16 articles et 42 fichiers AVIF distincts réellement décodés. Ce test a été corrigé : Pillow n’effectue pas un décodage complet avec Image.open seul ; im.load est maintenant appelé. Contrôles image, téléphone mobile/fixe, e-mail, WhatsApp prérempli, accueil, service et trois articles liés réussis.
- `tests/browser.cjs` : 80 cas sur 20 pages × 360/390/768/1440 px, aucune erreur ni ressource manquante détectée. Axe : aucune violation sur les 20 pages testées à 390 px. Menus, langues, FAQ, galerie, dialogs et contenu sans JavaScript vérifiés par le script. Cela ne constitue pas une certification d’accessibilité exhaustive.
- `tests/local-file.cjs` : 758 liens locaux et navigation FR/AR valides. `tests/language-menu.cjs` : 30 contrôles de position réussis.
- Trois règles explicites 301 conformes au schéma officiel Vercel ; leur exécution dans la nouvelle configuration n’est pas testable avec le simple serveur Python.

## Nouvelle série Lighthouse

Neuf passages successifs, Lighthouse 13.9.1, Chrome headless et serveur local identiques au script existant. Aucun autre test navigateur n’a tourné en parallèle. Toutes les nouvelles mesures sont conservées dans evidence/revalidation-2026-12-24/, séparément des mesures antérieures. Le runner peut maintenant recevoir NAJD_LH_EVIDENCE_DIR et renvoie un échec si un passage échoue.

| Profil | Avant optimisation historique | Optimisé précédent | Nouvelle mesure | LCP actuel | CLS actuel | TBT actuel |
|---|---:|---:|---:|---:|---:|---:|
{chr(10).join(rows)}

Performance mobile actuelle : {min(mobile)}–{max(mobile)} ; desktop : {min(desktop)}–{max(desktop)}. {targets} Les autres scores se lisent dans les neuf JSON bruts ; aucune moyenne ou meilleur passage choisi. Les différences par rapport au passage optimisé précédent sont une variabilité observée sur un paquet inchangé, pas un gain ou une régression attribuable à une modification du site. Les benchmarks CPU Lighthouse sont conservés dans comparison.json : par exemple, l’accueil arabe mobile passe de 1420 à 661,5, avec LCP pratiquement inchangé mais TBT nettement accru. Cette observation ne démontre pas à elle seule une cause unique. Les gains initiaux appartiennent à la phase documentée dans le rapport précédent. Les données terrain INP/CrUX restent indisponibles ; TBT n’est pas INP. La stabilité du travail de rendu/blocage doit être réévaluée sur un environnement isolé puis en préproduction. Aucune suppression d’animation ni changement CSS risqué n’est appliqué pour masquer cette limite.

## Relecture éditoriale et images

Huit intentions distinctes en FR et AR : prix/devis, réservation, trajet interurbain, transfert entre établissements, sortie/retour, visite à domicile, coordination d’évacuation et organisation funéraire. Titres, introductions, plans et conclusions sont cohérents avec ces intentions ; les articles restent centrés sur l’organisation, sans diagnostic ni prescription. Chaque version conserve une image de couverture et ses légendes, les illustrations étant distinguées des photographies client.

Le diagnostic complémentaire parcourt tous les champs éditoriaux des 16 versions : métadonnées et mots-clés principaux uniques par langue, pas de caractère de remplacement ni de long paragraphe exactement répété à l’intérieur d’un article. Le chevauchement lexical maximal des groupes de cinq mots est {editorial['mostSimilarPairs'][0]['fiveWordShingleJaccard']*100:.2f} %. Cette mesure n’est ni un score Google ni une preuve d’absence de cannibalisation ; les requêtes par page dans Search Console seront nécessaires après publication. Les prestations, les coordonnées, les droits d’images et la validation professionnelle restent du ressort de l’entreprise. Aucun tarif, agrément, résultat médical, auteur médecin ou témoignage n’a été inventé.

Les images optimisées étaient déjà présentes : sept familles d’articles avec AVIF et repli WebP, srcset et sizes adaptés, dimensions déclarées, couvertures prioritaires et images secondaires différées. Aucun surdimensionnement ou échec de décodage détecté. Les captures de référence et la revue des images restent disponibles dans evidence/ ; les captures nouvellement produites par la recette portent le préfixe after-. Le rendu mobile RTL de l’article prix a aussi été inspecté visuellement. Puisque le paquet public est identique aux empreintes de référence, cette passe n’introduit aucune nouvelle modification visuelle.

## Production existante et points externes

Le contrôle réseau réel porte sur l’ancien site en ligne, pas sur le paquet local : HTTP et le domaine sans www redirigent déjà en 308 vers HTTPS/www. /index.html y répond toujours 200, et l’accueil en ligne déclare encore une canonique sans www, contrairement à la nouvelle version locale. La configuration préparée doit être vérifiée en préproduction puis après un futur déploiement autorisé : réponses 301, paramètres, slashs, canoniques finales, cache, compression et 404. Aucune correction de production n’est prétendue ici.

La checklist PRODUCTION-CHECKLIST.md reste applicable : accord de l’entreprise sur contenus/contacts/images, première date de publication réelle, accord distinct de déploiement, contrôle des 20 URL sur le domaine, puis sitemap et inspection Search Console FR/AR, canonique choisie et suivi à 7/28/90 jours. Les liens WhatsApp ont été inspectés sans envoi de message ; aucun appel n’a été passé.

## Fichiers touchés par cette passe

- tests/performance.cjs : dossier de preuves configurable et code de sortie en erreur si un audit échoue.
- tests/article-release.py : décodage effectif de chaque AVIF distinct.
- tests/editorial-review.py : diagnostic éditorial local reproductible.
- tests/revalidation-report.py : génération de ce compte rendu à partir des preuves complètes.
- docs/seo/ : preuves, présent compte rendu et lien depuis SEO-FINAL-REPORT.md. Ces documents restent hors public/.

Les nombreuses modifications non commitées présentes à l’arrivée sont préservées. Aucun commit, push, déploiement, achat, changement DNS ou réglage de compte n’a été effectué.

## Commandes de cette revalidation

```powershell
node scripts/package-site.mjs
python -m http.server 8001 --directory public --bind 127.0.0.1
python tests/seo.py
python tests/article-release.py
python tests/redirect-config.py
node tests/clean-build.cjs
python tests/editorial-review.py
node tests/local-file.cjs
node tests/language-menu.cjs
python tests/live-check.py
$env:NAJD_TEST_WIDTHS='360,390,768,1440'
$env:NAJD_EVIDENCE_NAME='browser-revalidation-2026-12-24.json'
node tests/browser.cjs
$env:NAJD_LH_EVIDENCE_DIR='docs/seo/evidence/revalidation-2026-12-24'
node tests/performance.cjs
python tests/revalidation-report.py
```

Le contrôle git diff --check signale une ligne vide finale déjà présente dans assets/js/script.js ; ce travail utilisateur n’a pas été réécrit pour ce seul avertissement.

Références techniques : [LCP](https://web.dev/articles/optimize-lcp), [sitemaps](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap), [configuration Vercel](https://vercel.com/docs/project-configuration/vercel-json).

## État Git final

```text
{status}```
'''
(root/'docs/seo/SEO-REVALIDATION.md').write_text(text,encoding='utf-8')
report=root/'docs/seo/SEO-FINAL-REPORT.md';original=report.read_text(encoding='utf-8')
note='> Revalidation indépendante du 24 décembre 2026 : voir [SEO-REVALIDATION.md](SEO-REVALIDATION.md) pour les nouveaux passages Lighthouse et contrôles. Les mesures ci-dessous sont conservées comme historique de la première phase.\n\n'
if note not in original:
    heading,body=original.split('\n',1);report.write_text(heading+'\n\n'+note+body.lstrip('\n'),encoding='utf-8')
print('Revalidation report and comparison written; original optimization evidence retained.')
