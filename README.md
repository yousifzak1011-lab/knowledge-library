# Knowledge Library Web App

A browser-based book borrowing and return app. The GitHub Pages entry file is `index.html`.

## Publish with GitHub Pages

1. Create a GitHub repository for this site.
2. Upload every file in this folder to the repository's top level: `index.html`, `README.md`, `library_flowchart.svg`, and `flowchart_library.py`.
3. Open the repository's **Settings → Pages**.
4. Under **Build and deployment**, choose **Deploy from a branch**, select the `main` branch and `/ (root)`, then save.
5. After the Pages build completes, open the site URL shown in the Pages settings. A project site usually has this form: `https://YOUR-USERNAME.github.io/REPOSITORY-NAME/`.

GitHub Pages hosts static HTML, CSS, and JavaScript. The app saves names and loan records in the visitor's browser storage. Each browser/device has its own data; records are not shared or synchronized between users or devices. The app does not need a server or external libraries.

GitHub Pages sites are publicly available on the internet. Upload only the files in this folder. Do not upload local runtime data such as `library_data.json`.

## App features

- Create an account using a name, then sign in with that name.
- Optionally use the admin sign-in checkbox. The classroom demo password is `admin123`.
- Browse book categories and summaries.
- Open the project flowchart and read or download the Python source from inside the app.
- See available copy counts, add books to a cart, remove a cart item, and confirm borrowing.
- Review borrowed dates, return dates, and days remaining.
- Return a book on or after its due date.
- Use the responsive layout on desktop and mobile browsers.

## Classroom demo limitations

This is a static browser project. The admin password is visible in the JavaScript source, and name-only accounts are not protected by private passwords. Browser storage is local to one browser/device and can be edited or cleared by its user. Use this as a learning demonstration only; it is not suitable for real library accounts or shared inventory. For GitHub Pages, the website itself is public, so publish only the app files and never private user data.
