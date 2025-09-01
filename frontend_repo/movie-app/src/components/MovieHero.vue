<template>
  <main class="page">
    <section class="hero" :style="heroStyle" aria-labelledby="movie-title">
      <div class="bg-overlay" />

      <div class="container">
        <div class="poster-col">
          <img
            v-if="movie.Poster && movie.Poster !== 'N/A'"
            :src="movie.Poster"
            :alt="`${movie.Title} poster`"
            class="poster"
            loading="lazy"
          />
          <div v-else class="poster placeholder">No Poster</div>
        </div>

        <div class="content-col">
          <h1 id="movie-title" class="title">
            {{ movie.Title }}
            <span v-if="movie.Year" class="year">({{ movie.Year }})</span>
          </h1>

          <p class="meta" aria-hidden="false">
            <span class="meta-item">{{ movie.Runtime }}</span>
            <span class="meta-sep">•</span>
            <span class="meta-item">{{ movie.Rated }}</span>
            <span class="meta-sep">•</span>
            <span class="meta-item genre">{{ movie.Genre }}</span>
            <span class="meta-sep" v-if="movie.Released">•</span>
            <span class="meta-item" v-if="movie.Released">Released {{ movie.Released }}</span>
          </p>
          
          <div class="user-score-wrapper">
            <div class="user-score-circle" :class="scoreClass">
                {{ movie.imdbRating ? (parseFloat(movie.imdbRating) * 10).toFixed(0) + '%' : 'N/A' }}
            </div>
            <div class="user-score-text">
                <span>User Score</span>
            </div>
          </div>

          <div class="actions" role="toolbar" aria-label="movie actions">
            <button
              class="btn primary"
              @click="liked = !liked"
              :aria-pressed="String(liked)"
              aria-label="Like movie"
            >
              <span v-if="liked">❤️ Liked</span>
              <span v-else>🤍 Like</span>
            </button>

            <button
              class="btn outline"
              @click="watchlist = !watchlist"
              :aria-pressed="String(watchlist)"
              aria-label="Add to watchlist"
            >
              <span v-if="watchlist">✔ In Watchlist</span>
              <span v-else>➕ Watchlist</span>
            </button>
          </div>

          <div class="ratings" v-if="movie.Ratings && movie.Ratings.length">
            <div v-for="r in movie.Ratings" :key="r.Source" class="rating-chip" :title="r.Source">
              <strong class="src">{{ shortSource(r.Source) }}</strong>
              <span class="val">{{ r.Value }}</span>
            </div>
          </div>

          <section class="overview" aria-labelledby="overview-heading">
            <h2 id="overview-heading">Overview</h2>
            <p class="plot">
              <span v-if="!showFullPlot">
                {{ plotPreview }}
                <button v-if="isPlotLong" class="read-more" @click="showFullPlot = true" aria-expanded="false">Read more</button>
              </span>
              <span v-else>
                {{ movie.Plot }}
                <button v-if="isPlotLong" class="read-more" @click="showFullPlot = false" aria-expanded="true">Show less</button>
              </span>
            </p>
          </section>

          <dl class="facts">
            <div v-if="movie.Director"><dt>Director</dt><dd>{{ movie.Director }}</dd></div>
            <div v-if="movie.Writer"><dt>Writer</dt><dd>{{ movie.Writer }}</dd></div>
            <div v-if="movie.Actors"><dt>Cast</dt><dd>{{ movie.Actors }}</dd></div>
            <div v-if="movie.Language"><dt>Language</dt><dd>{{ movie.Language }}</dd></div>
            <div v-if="movie.Country"><dt>Country</dt><dd>{{ movie.Country }}</dd></div>
            <div v-if="movie.Awards"><dt>Awards</dt><dd>{{ movie.Awards }}</dd></div>
            <div v-if="movie.BoxOffice"><dt>Box Office</dt><dd>{{ movie.BoxOffice }}</dd></div>
          </dl>
        </div>
      </div>
    </section>

    <header class="sticky-header" :class="{ show: stickyVisible }" role="region" aria-hidden="false">
      <div class="sh-wrap">
        <img v-if="movie.Poster && movie.Poster !== 'N/A'" :src="movie.Poster" alt="" class="thumb" />
        <div class="sh-title">{{ movie.Title }}</div>
        <div class="sh-spacer" />
        <button class="btn sm" @click="liked = !liked" :aria-pressed="String(liked)" aria-label="Like">
          <span v-if="liked">❤️</span><span v-else>🤍</span>
        </button>
        <button class="btn sm" @click="watchlist = !watchlist" :aria-pressed="String(watchlist)" aria-label="Watchlist">
          <span v-if="watchlist">✔</span><span v-else>➕</span>
        </button>
      </div>
    </header>
  </main>
</template>

<script setup>
import { reactive, ref, computed, onMounted, onUnmounted, watch } from 'vue'
import axios from 'axios'

const movie = reactive({})
const liked = ref(false)
const watchlist = ref(false)
const stickyVisible = ref(false)
const showFullPlot = ref(false)

// simple keys scoped by imdb id so it won't collide with other pages
const STORAGE_LIKED = 'liked_tt3896198'
const STORAGE_WATCH = 'watch_tt3896198'

/* fetch movie */
async function fetchMovie() {
  try {
    const url = 'http://www.omdbapi.com/?i=tt3896198&apikey=d2132124'
    const { data } = await axios.get(url)
    Object.assign(movie, data || {})
  } catch (err) {
    // silent fail for demo
    console.error('Failed to fetch movie', err)
  }
}

/* hero background style (poster) */
const heroStyle = computed(() => {
  return movie.Poster && movie.Poster !== 'N/A'
    ? { backgroundImage: `url(${movie.Poster})`, backgroundSize: 'cover', backgroundPosition: 'center' }
    : { backgroundColor: '#071022' }
})

/* plot preview logic */
const PLOT_PREVIEW_LEN = 160
const isPlotLong = computed(() => (movie.Plot && movie.Plot.length > PLOT_PREVIEW_LEN) || false)
const plotPreview = computed(() => {
  if (!movie.Plot) return ''
  return isPlotLong.value ? movie.Plot.slice(0, PLOT_PREVIEW_LEN).trim() + '...' : movie.Plot
})

/* truncate rating source for chip */
function shortSource(src) {
  if (!src) return ''
  if (src.includes('Internet')) return 'IMDB'
  if (src.includes('Rotten')) return 'RT'
  if (src.includes('Metacritic')) return 'Meta'
  return src
}

// Added: Dynamic score class for conditional styling
const scoreClass = computed(() => {
  const score = parseFloat(movie.imdbRating);
  if (score >= 8.0) return 'high-score';
  if (score >= 6.0) return 'medium-score';
  return 'low-score';
});

/* scroll handler for sticky header */
function onScroll() {
  // threshold tuned for hero height; you can adjust
  stickyVisible.value = window.scrollY > 260
}

/* persist like/watch to localStorage */
watch(liked, (val) => {
  try { localStorage.setItem(STORAGE_LIKED, String(val)) } catch {}
})
watch(watchlist, (val) => {
  try { localStorage.setItem(STORAGE_WATCH, String(val)) } catch {}
})

onMounted(() => {
  // restore persisted state
  try { liked.value = localStorage.getItem(STORAGE_LIKED) === 'true' } catch {}
  try { watchlist.value = localStorage.getItem(STORAGE_WATCH) === 'true' } catch {}

  fetchMovie()
  window.addEventListener('scroll', onScroll, { passive: true })
})

onUnmounted(() => {
  window.removeEventListener('scroll', onScroll)
})
</script>

<style scoped>
/* Variables */
:root {
  --max-width: 1200px;
  --bg: #071022;
  --muted: rgba(255,255,255,0.76);
  --chip-bg: rgba(255,255,255,0.06);
}

/* PAGE */
.page {
  background: var(--bg);
  color: #fff;
  min-height: 100vh;
  font-family: Inter, system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial;
}

/* HERO with background poster */
.hero {
  position: relative;
  min-height: 60vh;
  display: flex;
  align-items: center;
  background-repeat: no-repeat;
  background-size: cover;
  background-position: center;
  padding: 36px 12px;
}
.bg-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(90deg, rgba(7,16,34,0.96) 0%, rgba(7,16,34,0.76) 45%, rgba(7,16,34,0.48) 100%);
  backdrop-filter: blur(4px);
  z-index: 0;
}

/* Container grid */
.container {
  position: relative;
  z-index: 1;
  width: 100%;
  max-width: var(--max-width);
  margin: 0 auto;
  display: grid;
  grid-template-columns: 260px 1fr;
  gap: 28px;
  align-items: start;
  padding: 18px;
}

/* Poster */
.poster-col { display: flex; align-items: start; }
.poster {
  width: 100%;
  border-radius: 12px;
  box-shadow: 0 8px 28px rgba(0,0,0,0.6);
  object-fit: cover;
}
.poster.placeholder {
  height: 360px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #1a2430;
  color: #9aa;
  border-radius: 12px;
}

/* Content column */
.content-col { min-width: 0; }
.title {
  font-size: clamp(20px, 3.8vw, 38px);
  margin: 0 0 6px 0;
  line-height: 1.08;
  font-weight: 700;
}
.year {
  color: var(--muted);
  font-weight: 600;
  margin-left: 6px;
}

/* Meta */
.meta { color: var(--muted); margin-bottom: 12px; display:flex; gap:8px; flex-wrap:wrap; align-items:center; font-size:14px; }
.meta-sep { opacity: 0.6; margin: 0 4px; }

/* Buttons */
.actions { display:flex; gap:10px; margin-bottom:14px; flex-wrap:wrap; }
.btn {
  border: none;
  border-radius: 999px;
  padding: 10px 16px;
  cursor: pointer;
  font-weight: 600;
  display:inline-flex;
  align-items:center;
  gap:8px;
}
.btn.primary {
  background: linear-gradient(90deg,#0ea5a8,#3b82f6);
  color: #fff;
}
.btn.outline {
  background: transparent;
  border: 1px solid rgba(255,255,255,0.08);
  color: #fff;
}

/* Ratings */
.ratings { display:flex; gap:8px; flex-wrap:wrap; margin-bottom:12px; }
.rating-chip {
  background: var(--chip-bg);
  padding: 6px 10px;
  border-radius: 999px;
  display:flex;
  gap:8px;
  align-items:center;
  font-size:13px;
}
.rating-chip .src { opacity:0.9; font-weight:700; margin-right:8px; }
.rating-chip .val { opacity:0.95; }

/* Overview */
.overview { margin-top:8px; margin-bottom:8px; }
.overview h2 { margin: 6px 0; font-size:16px; }
.plot { margin: 0; color: #e6eef8; font-size:15px; }
.read-more {
  margin-left: 8px;
  background: transparent;
  color: #9fcaff;
  border: none;
  cursor: pointer;
  font-weight: 600;
}

/* Facts */
.facts { margin-top: 12px; display:grid; grid-template-columns: max-content 1fr; gap:8px 16px; font-size:14px; color:var(--muted); }
.facts dt { font-weight:700; color:#dbeafe; }

/* Sticky header */
.sticky-header {
  position: sticky;
  top: 0;
  transform: translateY(-100%);
  transition: transform .25s ease;
  z-index: 60;
  backdrop-filter: blur(6px);
  border-bottom: 1px solid rgba(255,255,255,0.04);
  background: rgba(4,8,15,0.7);
}
.sticky-header.show { transform: translateY(0); }
.sh-wrap { max-width: var(--max-width); margin:0 auto; padding:8px 16px; display:flex; align-items:center; gap:12px; }
.thumb { width:34px; height:48px; object-fit:cover; border-radius:6px; box-shadow: 0 6px 12px rgba(0,0,0,0.5); }
.sh-title { font-weight:700; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; max-width:420px; }
.sh-spacer{ flex:1; }

/* Small buttons for sticky header */
.btn.sm { padding:6px 10px; border-radius:8px; font-size:13px; }

/* Added: User Score CSS */
.user-score-wrapper {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 20px;
}
.user-score-circle {
    width: 60px;
    height: 60px;
    display: flex;
    justify-content: center;
    align-items: center;
    font-weight: bold;
    color: #fff;
    border-radius: 50%;
    border: 4px solid;
}
.user-score-circle.high-score { border-color: #21d07a; } /* Green for high scores */
.user-score-circle.medium-score { border-color: #d2d531; } /* Yellow for medium scores */
.user-score-circle.low-score { border-color: #db0000; } /* Red for low scores */
.user-score-text {
    display: flex;
    flex-direction: column;
}


/* RESPONSIVE: medium screens */
@media (max-width: 1024px) {
  .container { grid-template-columns: 220px 1fr; gap:20px; padding:16px; }
  .poster.placeholder { height: 320px; }
}

/* RESPONSIVE: mobile */
@media (max-width: 720px) {
  .hero { min-height: auto; padding: 20px 8px; }
  .container {
    grid-template-columns: 1fr;
    gap: 16px;
    align-items: start;
    padding: 12px;
  }
  .poster { width: 180px; margin: 0 auto; }
  .poster-col { justify-content: center; }
  .title { font-size: clamp(18px, 6vw, 26px); text-align: center; }
  .meta { justify-content: center; text-align: center; }
  .actions { justify-content: center; }
  .facts { grid-template-columns: 1fr; }
  .sh-wrap { padding: 8px 12px; }
  .sh-title { max-width: 200px; }
  /* Align user score on mobile */
  .user-score-wrapper { justify-content: center; }
}
</style>