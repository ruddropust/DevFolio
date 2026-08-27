# DevFolio frontend

The frontend is a responsive React 18 single-page application built with Vite. It consumes the Django REST API, renders the CV-backed portfolio and blog, and provides a protected owner dashboard.

## Stack

- React 18 and React Router 6
- Vite 6
- TanStack React Query for server state and cache invalidation
- Axios for API requests and JWT refresh handling
- Lucide React for interface icons
- CSS custom properties for design tokens and responsive themes

## Prerequisites

- Node.js 18 or newer
- npm
- The backend running at `http://127.0.0.1:8000` (or a configured API URL)

## Install and run

```powershell
npm install
Copy-Item .env.example .env
npm run dev -- --host 127.0.0.1 --port 5173
```

Open <http://127.0.0.1:5173> in a browser.

For a production build:

```powershell
npm run build
npm run preview
```

The generated static files are written to `dist/`.

## Environment

Create `frontend/.env` when the API is not using its local default:

```env
VITE_API_URL=http://127.0.0.1:8000/api
```

Vite exposes only variables prefixed with `VITE_`. Restart the dev server after changing `.env`.

## Routes

### Public

| Route | Screen |
| --- | --- |
| `/` | Home and featured work |
| `/about` | Bio, skills, experience, education, achievements, and references |
| `/projects` | Searchable and filterable project list |
| `/projects/:slug` | Project detail |
| `/blog` | Published post list with category/tag filters |
| `/blog/:slug` | Post detail, likes, views, and comments |
| `/contact` | Contact form |
| `/login` | Owner sign-in |

### Protected

The dashboard requires a JWT-backed superuser session.

| Route | Screen |
| --- | --- |
| `/dashboard` | Overview metrics and recent activity |
| `/dashboard/posts` | Create posts, change each post’s Draft/Published status inline, and filter All/Published/Drafts |
| `/dashboard/projects` | Manage projects |
| `/dashboard/skills` | Manage skills and proficiency |
| `/dashboard/taxonomy` | Manage categories and tags |
| `/dashboard/comments` | Approve, unapprove, and delete comments |
| `/dashboard/messages` | Read, mark, and delete contact messages |
| `/dashboard/profile` | Edit profile metadata |

## Project structure

```text
src/
├── api/             Axios client and endpoint helpers
├── components/      Shared layout, UI states, and navigation
├── context/         Authentication and theme providers
├── pages/           Public pages and dashboard screens
├── routes/          Protected route guard
├── styles/          Design tokens, skins, and responsive CSS
├── App.jsx          Route definitions
└── main.jsx         React entry point
```

## API and authentication behavior

`src/api/axios.js` sets the API base URL, adds the access token as a Bearer header, and sends a persistent `X-Visitor-Id` for view/like tracking. When an access token expires, the client attempts one refresh using the stored refresh token; failed refreshes clear the session and redirect to `/login`.

React Query owns API reads and mutations. Successful dashboard mutations invalidate their related query so updated content is reflected without a full page reload.

## Visual themes

The header theme picker offers four skins that share the same content and routes:

- **Editorial** — warm, minimal, serif-led presentation.
- **Terminal** — dark developer grid, monospace typography, and green accent.
- **Neo-Brutalist** — bold type, thick borders, and offset shadows.
- **Gradient** — soft modern gradients, glass surfaces, and generous radii.

The selected skin is stored in `localStorage` as `devfolio_skin`. Light/dark mode is stored separately as `devfolio_theme`.

Design variables live in `src/styles/tokens.css`; component and responsive rules live in `src/styles/app.css`.

## Common tasks

```powershell
# Start development server
npm run dev

# Verify a production bundle
npm run build

# Serve the production bundle locally
npm run preview
```

If the page shows “data unavailable,” start the backend, confirm `VITE_API_URL`, and verify that the browser origin is listed in the backend `CORS_ALLOWED_ORIGINS` setting.
