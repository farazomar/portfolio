# Portfolio

Live site: https://farazomar.github.io/portfolio/

## Update the content

1. Open https://farazomar.github.io/portfolio/admin/
2. Choose **Sign In Using Access Token** and paste your GitHub token (first time only).
3. Edit **Resume content** and save. The site rebuilds by itself; progress is in the repo's **Actions** tab.

If a build fails, the live site stays as it was, and the Actions log names the field to fix.

### Create the token

GitHub → Settings → Developer settings → Fine-grained tokens → Generate new token:

- **Repository access:** only `portfolio`
- **Permissions:** Contents, read and write
- **Expiration:** set one, and create a new token when it runs out

Treat it like a password: paste it only into the admin page, and only on your own device. If it leaks, delete it on the same GitHub page.

### Undo an edit

Each save is a commit. Revert it with `git revert <commit>` and push.

## Change the layout

| File | What it holds |
| --- | --- |
| `content/resume.json` | All text |
| `admin/config.yml` | The admin form; add new fields here too |
| `_src/index.html.j2` | Page layout |
| `_src/build.py` | Builds `_site/` from the two above |

Preview locally:

```sh
python3 -m venv .venv
.venv/bin/pip install -r _src/requirements.txt
.venv/bin/python _src/build.py
python3 -m http.server -d _site
```
