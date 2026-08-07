# HBnB Evolution - Part 4: Simple Web Client

Plain HTML5 / CSS3 / vanilla JavaScript (ES6) front end for the HBnB API.
No build step, no framework — just static files.

## Files

- `index.html` — list of places, with a price filter and login-state-aware nav
- `login.html` — login form, stores the JWT in a cookie on success
- `place.html` — place details + reviews, shows "Write a review" only when logged in
- `add_review.html` — review submission form, redirects to `index.html` if not logged in
- `styles.css` — shared stylesheet for all four pages
- `scripts.js` — all client-side logic (auth, fetch calls, DOM rendering, filtering)
- `images/logo.png`, `images/icon.png` — placeholder logo/favicon (swap for your own; colors/images are flexible per the spec)

## Running it

This is static content, so any simple file server works:

```bash
cd part4
python3 -m http.server 8000
```

Then open `http://localhost:8000/index.html` in your browser. **Do not**
open the HTML files directly via `file://` — `fetch()` calls to the API
can behave inconsistently under `file://` in some browsers, and the CORS
error is easier to diagnose from an actual `http://` origin.

## Pointing it at your API

Edit the very first constant in `scripts.js`:

```javascript
const API_BASE_URL = 'http://127.0.0.1:5000/api/v1';
```

Change this if your backend runs somewhere else.

## CORS — you will need this

Opening `index.html` from `http://localhost:8000` while your API runs on
`http://127.0.0.1:5000` counts as a cross-origin request. Without CORS
headers, the browser blocks the response before your JavaScript ever sees
it, and you'll see something like:

```
Access to fetch at 'http://127.0.0.1:5000/api/v1/places/' from origin
'http://localhost:8000' has been blocked by CORS policy
```

Fix it on the **backend** (part3), not the frontend — add `flask-cors`:

```bash
pip install flask-cors
```

Then in your `app/__init__.py` (or wherever `create_app()` builds the
Flask app), add:

```python
from flask_cors import CORS

# ... inside create_app(), after app = Flask(__name__) ...
CORS(app, resources={r"/api/*": {"origins": "*"}})
```

`origins: "*"` is fine for local development; restrict it to your actual
frontend origin before deploying anywhere real.

## API response shape this client expects

- `GET /places/` → array of `{ id, title, price, ... }`
- `GET /places/<id>` → `{ id, title, description, price, owner: { first_name, last_name }, amenities: [{ name }], reviews: [{ text, rating, user: { first_name, last_name } }] }`
- `POST /auth/login` → `{ access_token }`
- `POST /reviews/` → `{ text, rating, place_id, user_id, ... }`

`scripts.js` is defensive about field names — it falls back from `title`
to `name`, and from `text` to `comment`, in case your API uses slightly
different keys. If your reviews endpoint doesn't return a nested `user`
object (only a `user_id`), reviewer names will show as "Guest" instead of
an actual name — nest the reviewer's name in the review response if you
want real names displayed (see `Review.to_dict()` in part3 for an
example).

## Testing checklist

- [ ] Log in with valid credentials → redirected to `index.html`, login link disappears
- [ ] Log in with invalid credentials → error message shown, no redirect
- [ ] `index.html` shows all places as cards with name, price, and a working "View Details" link
- [ ] Price filter (10 / 50 / 100 / All) hides/shows cards without a page reload
- [ ] `place.html?id=<id>` shows full details, amenities, and existing reviews
- [ ] "Write a review" only appears on `place.html` when logged in
- [ ] Visiting `add_review.html` directly while logged out redirects to `index.html`
- [ ] Submitting a review while logged in shows a success message and the review appears next time `place.html` is loaded
