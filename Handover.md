# Handover — GT4 Windows natif / objectif 100 FPS

Date du bilan : 2026-12-07
Dépôt : `flamm789/gt4-staticrecomp`
Branche : `gt4-native-100fps`

## État de publication

- Le dernier travail existant était le commit `e73a8207` (`Make Windows reference preparation resumable after interruption`).
- Il est bien publié sur `origin/gt4-native-100fps` ; le SHA GitHub vérifié est
  `e73a82072124105b2fd147396f68a9274b97d28e`.
- Le commit ajoute la reprise sûre de la préparation Windows (disc, capsules, port Vulkan et tables VU), avec conservation des sorties incomplètes.
- Le présent fichier a été publié dans le commit `870bede7` (puis le nettoyage Markdown dans `544a7df7`). Aucun fichier non suivi ou modification étrangère n’a été trouvé avant sa création.

## Verdict technique court

Le dépôt contient un moteur Windows hybride de static recompilation et une référence jouable historique pour la cible américaine v2.00. Il ne contient pas encore une version PAL SCES-51719 autonome, construite et validée. La branche actuelle prépare les entrées, les contrôles et les études ; elle n’implémente pas encore le découplage PAL 50 Hz / affichage 100 Hz.

| Fonction | Réellement implémenté et vérifié | Préparé/documenté | Non vérifié ou à développer |
|---|---|---|---|
| Exécution Windows sans PCSX2 | Chemin natif hybride/AOT pour les références américaines, validé dans les historiques du projet | Kit de préparation Windows et pins | Exécutable PAL autonome |
| Menus et courses | Historiques USA, avec tests headless et essais propriétaire selon les versions | Recettes de build et de lancement | Menus/course PAL |
| Graphismes | Runtime CoreGS/Vulkan et chemin GSdx existants pour la cible USA | Comparaisons, captures et mesures | Parité PAL et rendu à 100 Hz |
| Physique/chrono | Pas fixe de la cible étudiée, replays et contrôles de déterminisme documentés | Analyse du découplage | Pas PAL confirmé ; aucune physique à 100 Hz |
| Commandes/audio | Adaptateurs Windows et fixtures présents ; essais réels PAL à faire | Profils manette/DFGT et checklist | Validation matérielle PAL complète |
| 60 FPS | Mesures historiques USA autour de 60 VBlanks/s (certaines scènes à 58,9) | Témoin Windows 60 FPS et analyseurs | 60/50 FPS mesurés sur l’exemplaire PAL |
| 100 FPS | Aucun résultat de jeu mesuré | Études N1/N2 et plan de présentation | Implémentation, mesure et validation |

PCSX2 n’est pas requis pour l’exécutable natif USA historique. Pour l’édition PAL, PCSX2 reste actuellement le seul témoin de jeu à utiliser : le port PAL n’a pas encore été produit.

## Ce qui est effectivement porté

Le projet n’est pas une réécriture complète du moteur. Il combine :

- code EE du jeu recompilé en AOT, avec exécution VU/IOP et modèles des périphériques PS2 ;
- front-end GS, CoreGS/Vulkan, présentation Win32, audio Windows et entrées SDL/XInput/volant ;
- cartes mémoire, replays, diagnostics et chemins de comparaison PCSX2/GSdx.

Cette architecture est fonctionnelle pour les références USA déjà qualifiées, mais les bibliothèques AOT et certains artefacts privés nécessaires à une nouvelle préparation ne sont pas dans le dépôt public.

## Timing PAL et correctifs PCSX2

L’analyse des ressources PCSX2 demandées (`issue #269`, `SCES-51719_44A61C8F.pnach` et le fil Kingdom Hearts II) ne démontre pas l’existence d’un multiplicateur global de la simulation GT4 à 100 Hz.

- Les correctifs PNACH connus agissent sur des adresses et des usages précis (mode d’affichage, chrono ou vitesse d’un sous-système). Ils ne constituent pas une preuve d’un pas physique global 100 Hz.
- Les facteurs de correction de véhicules/IA et les corrections du chronomètre ne doivent pas être confondus avec le moteur physique entier.
- L’étude native confirme, pour la cible USA analysée, un chrono de course avancé de `+50` unités de `1/3000 s` par pas et un pas de simulation `1/60 s`. Le rapport communautaire PAL suggère 50 Hz, mais cette valeur n’est pas encore mesurée sur l’ISO de l’utilisateur.
- Un overclock de l’Emotion Engine pourrait augmenter la marge de calcul ; il ne résout ni le calendrier PAL, ni la présentation 100 Hz, ni la conservation de la physique à 50 Hz.

La voie recommandée reste donc : simulation PAL fixe à 50 Hz, puis passes de rendu/interpolation et ordonnanceur de présentation à 100 Hz. Accélérer le pas physique modifierait chrono, IA, collisions, replays et fantômes.

## Vérifications disponibles

Vérifications déjà consignées dans le dépôt :

- deux tests Python ciblés du mécanisme de reprise VU (promotion et restauration après échec), passés sous Linux dans le journal du 2026-12-06 ;
- vérifications de l’identification PAL, 24 tests Python disque/EE, fixture C++ de mapping et analyse synthétique des scripts PowerShell, consignées dans le journal du 2026-11-25 ;
- historiques de tests headless, de comparaison d’images, de chrono et de déterminisme pour les builds USA précédents.

Non vérifié dans cet environnement et explicitement à ne pas présenter comme acquis : compilation Windows complète, PowerShell sur la machine cible, génération des bibliothèques AOT privées, démarrage du jeu PAL, course PAL, mesure PresentMon à 100 Hz, audio/volant réels et stabilité GPU.

Le présent handover n’a lancé aucune nouvelle compilation ni aucun nouveau test de jeu ; il a seulement vérifié l’état Git et la référence distante avant publication.

## Travail impératif sur le PC Windows

1. Exécuter `tools/windows-reference60/Inspect-PAL.ps1` sur l’ISO locale SCES-51719 et conserver le seul fichier `pal-report.json` à transmettre. Ne pas transmettre l’ISO, `CORE.GT4`, les cartes mémoire ni les fichiers extraits.
2. Dans PCSX2, confirmer le couple série/CRC, le mode PAL à vitesse normale (50 affichés), le démarrage des menus, une course, le chrono, la manette/DFGT, l’audio et une sauvegarde sur une copie de carte mémoire.
3. Conserver les journaux et mesures locales (chrono, VBlank, cadence affichée). Pour le témoin USA 60 FPS, utiliser le kit `tools/windows-reference60` uniquement si les entrées privées épinglées sont disponibles.
4. Pour une compilation source, fournir localement les artefacts privés exigés par `Prepare-GT4.ps1` (ELF/AOT, capsules runtime, tables VU et port épinglés), ainsi que l’outillage Windows indiqué dans le guide. Ces artefacts ne sont pas présents dans GitHub public et ne doivent pas être remplacés par des fichiers de jeu envoyés dans le chat.

## Feuille de route vers PAL autonome et 100 FPS

1. **Identification et témoin PAL.** Valider série/CRC et empreintes ; établir un run PCSX2 50 Hz reproductible avec chrono, entrées, audio, sauvegarde et replay.
2. **Port PAL AOT.** Produire un manifeste PAL séparé, reconstruire ELF/EE/VU/IOP avec provenance, puis obtenir un exécutable Windows qui boote et atteint les menus.
3. **Parité jouable.** Valider course, collisions, IA, chrono, replays/fantômes, commandes, audio, mémoire et rendu contre PCSX2 PAL. Tant que cette étape n’est pas passée, aucune mesure 100 FPS n’est probante.
4. **Référence 50 Hz.** Garder la simulation, le VBlank invité, les horloges et les compteurs physiques à 50 Hz ; mesurer le rythme réel et la stabilité sous Windows.
5. **Découplage du rendu.** Ajouter un plan de rendu-only (ou interpolation de l’état de rendu) qui ne relance pas la physique. Auditer les mutations de rendu, le DMA/GS, les readbacks, le HUD, les effets et l’audio.
6. **Présentation 100 Hz.** Ajouter l’ordonnanceur hôte 100 Hz, VRR ou mode écran compatible, puis mesurer les images réellement affichées avec PresentMon. Le coût des passes supplémentaires doit rester compatible avec la scène la plus lourde.
7. **Qualification finale.** Comparer plusieurs courses et menus, vérifier chrono/IA/collisions bit-déterministes, replays identiques, absence d’accélération audio, latence, pertes de frames et retour de force ; publier ensuite un build et ses manifestes.

### Obstacles principaux

Le PAL a probablement plusieurs constantes de cadence et des données/entrées ELF différentes ; aucun multiplicateur unique n’est confirmé. Au-dessus de 60 Hz, le coût EE/VU/GS et les readbacks peut dépasser le budget d’une image, tandis que le maintien de la simulation à 50 Hz impose une séparation stricte entre état physique et présentation. Les artefacts AOT privés et les essais matériels Windows restent donc les deux prérequis immédiats.

## Documents de référence

- [État courant](docs/STATUS.md)
- [Étude high-FPS](docs/HIGH-FPS-STUDY.md)
- [Étude native à fréquence variable](docs/NATIVE-VARIABLE-FPS-STUDY.md)
- [Kit Windows 60 FPS](tools/windows-reference60/README.fr.md)
- [Guide PAL](tools/windows-reference60/PAL.fr.md)
- [Journal du 2026-12-06](docs/journal/2026-12-06.md)
