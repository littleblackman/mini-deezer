# Mini Deezer

Une petite télécommande de musique pour Linux, toujours au-dessus des autres fenêtres : titre, artiste, album, pochette, lecture et volume.

Mini Deezer est libre et gratuit : utilisez-le, modifiez-le, partagez-le ([licence MIT](LICENSE)).

Il pilote la musique déjà ouverte dans votre navigateur ou votre application. Il ne demande aucun compte et ne télécharge aucun morceau. Il cherche d'abord Deezer, mais marche aussi avec les autres lecteurs compatibles MPRIS, comme Spotify, VLC, ou YouTube dans Firefox ou Chrome.

## Installer

Sous Ubuntu ou Debian :

```bash
sudo apt install python3-tk python3-pil playerctl pulseaudio-utils
git clone https://github.com/littleblackman/mini-deezer.git
cd mini-deezer
./install.sh
```

Le lanceur apparaît dans le menu des applications et sur le bureau. Pour lancer sans installer : `python3 mini_deezer.py`.

## Utiliser

1. Lancez une musique, par exemple sur [deezer.com](https://www.deezer.com).
2. Ouvrez Mini Deezer : le morceau s'affiche en 2 secondes environ.

| Bouton | Effet |
|---|---|
| ⏮ ⏯ ⏭ | Morceau précédent, lecture ou pause, morceau suivant |
| 🔉 🔊 🔇 | Volume de l'ordinateur, par pas de 5 % |
| Nom du lecteur | Choisir un autre lecteur |
| ⟳ | Chercher à nouveau les lecteurs ouverts |

**Rien ne s'affiche ?** `python3 show_metadata.py` liste les lecteurs détectés et ce qu'ils transmettent.

## À savoir

Projet personnel, sans lien avec Deezer. Deezer est une marque de son propriétaire.
