// =========================================================
// HBnB — Client-side application logic
// =========================================================

// Point this at wherever your Flask API is running.
// Change this one line if your API lives somewhere else.
const API_BASE_URL = 'http://127.0.0.1:5000/api/v1';

// Lorem Picsum serves real, freely-licensed photography with no
// attribution required. Seeding by place id keeps each place's photo
// consistent across page loads without needing an image field in the API.
function photoUrlForPlace(place, width = 640, height = 480) {
  const seed = encodeURIComponent(place.id || placeName(place) || 'hbnb');
  return `https://picsum.photos/seed/${seed}/${width}/${height}`;
}

function curatedPhotoUrl(seed, width = 1600, height = 900) {
  return `https://picsum.photos/seed/${encodeURIComponent(seed)}/${width}/${height}`;
}

// ---------------------------------------------------------
// Cookie helpers
// ---------------------------------------------------------

function setCookie(name, value, days = 1) {
  const expires = new Date(Date.now() + days * 24 * 60 * 60 * 1000).toUTCString();
  document.cookie = `${name}=${value}; expires=${expires}; path=/`;
}

function getCookie(name) {
  const match = document.cookie
    .split('; ')
    .find((row) => row.startsWith(`${name}=`));
  return match ? match.split('=')[1] : null;
}

function deleteCookie(name) {
  document.cookie = `${name}=; expires=Thu, 01 Jan 1970 00:00:00 UTC; path=/;`;
}

// ---------------------------------------------------------
// Small shared helpers
// ---------------------------------------------------------

function getPlaceIdFromURL() {
  const params = new URLSearchParams(window.location.search);
  return params.get('id');
}

function escapeHTML(str) {
  const div = document.createElement('div');
  div.textContent = str ?? '';
  return div.innerHTML;
}

// Normalizes field names in case the API uses slightly different keys
// (e.g. "title" vs "name", "text" vs "comment").
function placeName(place) {
  return place.title || place.name || 'Untitled place';
}

function reviewText(review) {
  return review.text || review.comment || '';
}

function reviewUserLabel(review) {
  if (review.user) {
    return `${review.user.first_name ?? ''} ${review.user.last_name ?? ''}`.trim() || 'Guest';
  }
  return review.user_name || 'Guest';
}

// ---------------------------------------------------------
// Shared: update the login link based on auth state
// ---------------------------------------------------------

function updateLoginLinkVisibility() {
  const loginLink = document.getElementById('login-link');
  if (!loginLink) return;

  const token = getCookie('token');
  loginLink.style.display = token ? 'none' : 'inline-block';
}

// Sets a background photo on any element with a data-photo-seed attribute
// (used for the index hero and the login/add-review side panels).
function applyBackgroundPhotos() {
  document.querySelectorAll('[data-photo-seed]').forEach((el) => {
    const seed = el.dataset.photoSeed;
    el.style.backgroundImage = `url('${curatedPhotoUrl(seed)}')`;
  });
}

// ---------------------------------------------------------
// LOGIN PAGE
// ---------------------------------------------------------

async function loginUser(email, password) {
  const response = await fetch(`${API_BASE_URL}/auth/login`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ email, password }),
  });
  return response;
}

function initLoginPage() {
  const loginForm = document.getElementById('login-form');
  if (!loginForm) return;

  const authPhoto = document.getElementById('auth-photo');
  if (authPhoto) {
    authPhoto.style.backgroundImage = `url('${curatedPhotoUrl('hbnb-login-suite')}')`;
  }

  loginForm.addEventListener('submit', async (event) => {
    event.preventDefault();

    const email = document.getElementById('email').value.trim();
    const password = document.getElementById('password').value;
    const messageEl = document.getElementById('login-message');
    messageEl.textContent = '';
    messageEl.className = 'form-message';

    try {
      const response = await loginUser(email, password);

      if (response.ok) {
        const data = await response.json();
        setCookie('token', data.access_token, 1);
        window.location.href = 'index.html';
      } else {
        let errorText = 'Invalid email or password.';
        try {
          const errorData = await response.json();
          if (errorData.error) errorText = errorData.error;
        } catch (_) {
          // response body wasn't JSON — keep the default message
        }
        messageEl.textContent = errorText;
        messageEl.className = 'form-message error';
      }
    } catch (err) {
      messageEl.textContent = 'Could not reach the server. Please try again.';
      messageEl.className = 'form-message error';
    }
  });
}

// ---------------------------------------------------------
// INDEX PAGE (list of places)
// ---------------------------------------------------------

async function fetchPlaces(token) {
  const headers = {};
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE_URL}/places/`, { headers });

  if (!response.ok) {
    throw new Error(`Failed to fetch places (status ${response.status})`);
  }

  return response.json();
}

function createPlaceCard(place, index) {
  const card = document.createElement('article');
  card.className = 'place-card';
  card.dataset.price = place.price ?? 0;
  card.style.animationDelay = `${Math.min(index, 8) * 70}ms`;

  const photoWrap = document.createElement('div');
  photoWrap.className = 'card-photo';

  const img = document.createElement('img');
  img.src = photoUrlForPlace(place);
  img.alt = placeName(place);
  img.loading = 'lazy';
  photoWrap.appendChild(img);

  const priceTag = document.createElement('span');
  priceTag.className = 'place-price-tag';
  priceTag.textContent = `$${place.price ?? 0}`;
  photoWrap.appendChild(priceTag);

  const title = document.createElement('h3');
  title.textContent = placeName(place);

  const price = document.createElement('p');
  price.className = 'place-price';
  price.textContent = `$${place.price ?? 0} / night`;

  const link = document.createElement('a');
  link.className = 'details-button';
  link.href = `place.html?id=${encodeURIComponent(place.id)}`;
  link.textContent = 'View Details';

  card.appendChild(photoWrap);
  card.appendChild(title);
  card.appendChild(price);
  card.appendChild(link);

  return card;
}

function displayPlaces(places) {
  const container = document.getElementById('places-list');
  if (!container) return;

  container.innerHTML = '';

  if (!places || places.length === 0) {
    const empty = document.createElement('p');
    empty.className = 'empty-state';
    empty.textContent = 'No places found.';
    container.appendChild(empty);
    return;
  }

  places.forEach((place, index) => {
    container.appendChild(createPlaceCard(place, index));
  });
}

function applyPriceFilter() {
  const filter = document.getElementById('price-filter');
  if (!filter) return;

  const selected = filter.value;
  const cards = document.querySelectorAll('#places-list .place-card');

  cards.forEach((card) => {
    const price = parseFloat(card.dataset.price);
    const show = selected === 'all' || price <= parseFloat(selected);
    card.style.display = show ? '' : 'none';
  });
}

async function initIndexPage() {
  const placesList = document.getElementById('places-list');
  if (!placesList) return;

  updateLoginLinkVisibility();

  const heroEl = document.getElementById('index-hero');
  if (heroEl) {
    heroEl.style.backgroundImage = `url('${curatedPhotoUrl('hbnb-index-hero')}')`;
  }

  const token = getCookie('token');

  try {
    const places = await fetchPlaces(token);
    displayPlaces(places);
  } catch (err) {
    placesList.innerHTML = '<p class="empty-state">Could not load places right now. Please try again later.</p>';
  }

  const priceFilter = document.getElementById('price-filter');
  if (priceFilter) {
    priceFilter.addEventListener('change', applyPriceFilter);
  }
}

// ---------------------------------------------------------
// PLACE DETAILS PAGE
// ---------------------------------------------------------

async function fetchPlaceDetails(token, placeId) {
  const headers = {};
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE_URL}/places/${encodeURIComponent(placeId)}`, { headers });

  if (!response.ok) {
    throw new Error(`Failed to fetch place details (status ${response.status})`);
  }

  return response.json();
}

function renderPlaceDetails(place) {
  const container = document.getElementById('place-details');
  if (!container) return;

  container.innerHTML = '';

  // Populate and reveal the hero with this place's name + photo
  const heroEl = document.getElementById('place-hero');
  const heroTitle = document.getElementById('place-hero-title');
  if (heroEl && heroTitle) {
    heroTitle.textContent = placeName(place);
    heroEl.style.backgroundImage = `url('${photoUrlForPlace(place, 1600, 900)}')`;
    heroEl.style.display = 'flex';
  }

  const wrapper = document.createElement('div');
  wrapper.className = 'place-details';

  const info = document.createElement('div');
  info.className = 'place-info';

  const owner = place.owner
    ? `${place.owner.first_name ?? ''} ${place.owner.last_name ?? ''}`.trim()
    : 'Unknown host';

  info.innerHTML = `
    <p><span class="label">Hosted by:</span> ${escapeHTML(owner)}</p>
    <p><span class="label">Price:</span> $${escapeHTML(String(place.price ?? 0))} / night</p>
    <p><span class="label">Description:</span> ${escapeHTML(place.description || 'No description provided.')}</p>
  `;

  if (place.amenities && place.amenities.length > 0) {
    const amenitiesLabel = document.createElement('p');
    amenitiesLabel.innerHTML = '<span class="label">Amenities:</span>';
    info.appendChild(amenitiesLabel);

    const amenitiesList = document.createElement('ul');
    amenitiesList.className = 'amenities-list';
    place.amenities.forEach((amenity) => {
      const li = document.createElement('li');
      li.textContent = amenity.name || amenity;
      amenitiesList.appendChild(li);
    });
    info.appendChild(amenitiesList);
  }

  wrapper.appendChild(info);
  container.appendChild(wrapper);
}

function initScrollReveal(selector) {
  const elements = document.querySelectorAll(selector);
  if (elements.length === 0) return;

  if (!('IntersectionObserver' in window)) {
    elements.forEach((el) => el.classList.add('is-visible'));
    return;
  }

  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          observer.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.15 }
  );

  elements.forEach((el) => observer.observe(el));
}

function renderReviews(reviews) {
  const container = document.getElementById('reviews-list');
  if (!container) return;

  container.innerHTML = '';

  if (!reviews || reviews.length === 0) {
    const empty = document.createElement('p');
    empty.className = 'empty-state';
    empty.textContent = 'No reviews yet. Be the first to write one!';
    container.appendChild(empty);
    return;
  }

  reviews.forEach((review) => {
    const card = document.createElement('article');
    card.className = 'review-card';

    const meta = document.createElement('div');
    meta.className = 'review-meta';

    const user = document.createElement('span');
    user.className = 'review-user';
    user.textContent = reviewUserLabel(review);

    const rating = document.createElement('span');
    rating.className = 'review-rating';
    rating.textContent = `${'★'.repeat(review.rating || 0)}${'☆'.repeat(5 - (review.rating || 0))}`;

    meta.appendChild(user);
    meta.appendChild(rating);

    const comment = document.createElement('p');
    comment.className = 'review-comment';
    comment.textContent = reviewText(review);

    card.appendChild(meta);
    card.appendChild(comment);
    container.appendChild(card);
  });

  // A few signature scroll-reveal moments, not animation everywhere.
  initScrollReveal('.review-card');
}

async function initPlaceDetailsPage() {
  const detailsContainer = document.getElementById('place-details');
  if (!detailsContainer) return;

  updateLoginLinkVisibility();

  const placeId = getPlaceIdFromURL();
  const token = getCookie('token');
  const addReviewSection = document.getElementById('add-review');
  const addReviewLink = document.getElementById('add-review-link');

  if (!placeId) {
    detailsContainer.innerHTML = '<p class="empty-state">No place specified.</p>';
    return;
  }

  if (addReviewSection) {
    addReviewSection.style.display = token ? 'block' : 'none';
  }
  if (addReviewLink) {
    addReviewLink.href = `add_review.html?id=${encodeURIComponent(placeId)}`;
  }

  try {
    const place = await fetchPlaceDetails(token, placeId);
    renderPlaceDetails(place);
    renderReviews(place.reviews);
  } catch (err) {
    detailsContainer.innerHTML = '<p class="empty-state">Could not load this place right now.</p>';
  }
}

// ---------------------------------------------------------
// ADD REVIEW PAGE
// ---------------------------------------------------------

function checkAuthenticationOrRedirect() {
  const token = getCookie('token');
  if (!token) {
    window.location.href = 'index.html';
    return null;
  }
  return token;
}

async function submitReview(token, placeId, text, rating) {
  return fetch(`${API_BASE_URL}/reviews/`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify({ text, rating, place_id: placeId }),
  });
}

async function initAddReviewPage() {
  const reviewForm = document.getElementById('review-form');
  if (!reviewForm) return;

  const token = checkAuthenticationOrRedirect();
  if (!token) return; // already redirecting

  updateLoginLinkVisibility();

  const authPhoto = document.getElementById('auth-photo');
  if (authPhoto) {
    authPhoto.style.backgroundImage = `url('${curatedPhotoUrl('hbnb-review-desk')}')`;
  }

  const placeId = getPlaceIdFromURL();
  const placeNameEl = document.getElementById('review-place-name');

  if (!placeId) {
    if (placeNameEl) placeNameEl.textContent = 'No place specified.';
    reviewForm.style.display = 'none';
    return;
  }

  if (placeNameEl) {
    try {
      const place = await fetchPlaceDetails(token, placeId);
      placeNameEl.textContent = `“Reviewing ${placeName(place)}”`;
    } catch (_) {
      // keep the default quote if the lookup fails
    }
  }

  reviewForm.addEventListener('submit', async (event) => {
    event.preventDefault();

    const text = document.getElementById('review-text').value.trim();
    const rating = parseInt(document.getElementById('rating').value, 10);
    const messageEl = document.getElementById('review-message');
    messageEl.textContent = '';
    messageEl.className = 'form-message';

    if (!text) {
      messageEl.textContent = 'Please write a review before submitting.';
      messageEl.className = 'form-message error';
      return;
    }

    try {
      const response = await submitReview(token, placeId, text, rating);

      if (response.ok) {
        messageEl.textContent = 'Review submitted successfully!';
        messageEl.className = 'form-message success';
        reviewForm.reset();
      } else {
        let errorText = 'Failed to submit review.';
        try {
          const errorData = await response.json();
          if (errorData.error) errorText = errorData.error;
        } catch (_) {
          // ignore non-JSON error body
        }
        messageEl.textContent = errorText;
        messageEl.className = 'form-message error';
      }
    } catch (err) {
      messageEl.textContent = 'Could not reach the server. Please try again.';
      messageEl.className = 'form-message error';
    }
  });
}

// ---------------------------------------------------------
// Bootstrap: run the right init function for whichever
// page happens to be loaded.
// ---------------------------------------------------------

document.addEventListener('DOMContentLoaded', () => {
  updateLoginLinkVisibility();
  applyBackgroundPhotos();
  initLoginPage();
  initIndexPage();
  initPlaceDetailsPage();
  initAddReviewPage();
});
