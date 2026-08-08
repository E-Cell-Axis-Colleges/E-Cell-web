/* ==========================================================================
   E-CELL AXIS COLLEGES - MAIN WEBSITE SCRIPT (GALLERY & EVENTS)
   Simple, clean script rendering Photo Gallery & Events in single scrolling page
   ========================================================================== */

// --------------------------------------------------------------------------
// 1. DATA: GALLERY MEMORIES
// --------------------------------------------------------------------------
const galleryPhotos = [
  {
    id: 1,
    title: "National E-Summit 2026 Keynote Stage",
    category: "E-SUMMIT",
    imageUrl: "assets/images/esummit_keynote.jpg"
  },
  {
    id: 2,
    title: "36-Hour National Hackathon Coding Sprint",
    category: "HACKATHONS",
    imageUrl: "assets/images/hackathon_coding.jpg"
  },
  {
    id: 3,
    title: "Seed Pitch Competition Winners",
    category: "PITCH NIGHTS",
    imageUrl: "assets/images/pitch_competition.jpg"
  },
  {
    id: 4,
    title: "Core Student Team & Mentors Meet",
    category: "TEAM LIFE",
    imageUrl: "assets/images/team_celebration.jpg"
  },
  {
    id: 5,
    title: "Venture Capital & Angel Investor Panel",
    category: "GUEST LECTURES",
    imageUrl: "https://images.unsplash.com/photo-1475721027785-f74eccf877e2?q=80&w=1200&auto=format&fit=crop"
  },
  {
    id: 6,
    title: "UI/UX & Rapid Prototyping Workshop",
    category: "WORKSHOPS",
    imageUrl: "https://images.unsplash.com/photo-1531403009284-440f080d1e12?q=80&w=1200&auto=format&fit=crop"
  },
  {
    id: 7,
    title: "Incubation Center Ribbon Cutting Ceremony",
    category: "E-SUMMIT",
    imageUrl: "https://images.unsplash.com/photo-1511578314322-379afb476865?q=80&w=1200&auto=format&fit=crop"
  },
  {
    id: 8,
    title: "AI Startup Bootcamp & Mentorship Session",
    category: "WORKSHOPS",
    imageUrl: "https://images.unsplash.com/photo-1522071820081-009f0129c71c?q=80&w=1200&auto=format&fit=crop"
  },
  {
    id: 9,
    title: "Youth Entrepreneurship Fireside Chat",
    category: "GUEST LECTURES",
    imageUrl: "https://images.unsplash.com/photo-1515187029135-18ee286d815b?q=80&w=1200&auto=format&fit=crop"
  }
];

// --------------------------------------------------------------------------
// 2. DATA: EVENTS & PROGRAMS
// --------------------------------------------------------------------------
const eventsData = [
  {
    id: 101,
    title: "National Startup Expo & Investor Pitch 2026",
    category: "upcoming",
    typeLabel: "UPCOMING • SUMMIT",
    date: "March 15, 2026",
    time: "10:00 AM - 05:00 PM",
    venue: "Main Campus Auditorium",
    image: "assets/images/upcoming_summit.jpg",
    description: "Annual flagship expo featuring 50+ student startups pitching directly to seed investors, angel funds & incubators.",
    isUpcoming: true
  },
  {
    id: 102,
    title: "36-Hour Hackathon: Build with AI & Web3",
    category: "hackathon",
    typeLabel: "UPCOMING • HACKATHON",
    date: "March 28, 2026",
    time: "09:00 AM (Overnight)",
    venue: "Cyber Innovation Lab",
    image: "assets/images/hackathon_coding.jpg",
    description: "Intensive 36-hour coding marathon to solve real industry challenges with $5,000+ total cash prize pool.",
    isUpcoming: true
  },
  {
    id: 103,
    title: "Product Design & Prototyping Masterclass",
    category: "workshop",
    typeLabel: "UPCOMING • WORKSHOP",
    date: "April 05, 2026",
    time: "02:00 PM - 05:30 PM",
    venue: "Design Thinking Studio",
    image: "https://images.unsplash.com/photo-1531403009284-440f080d1e12?q=80&w=1200&auto=format&fit=crop",
    description: "Learn UI/UX design, wireframing & rapid prototyping using Figma & modern no-code tools.",
    isUpcoming: true
  },
  {
    id: 104,
    title: "National E-Summit Keynote Address",
    category: "past",
    typeLabel: "PAST HIGHLIGHT",
    date: "Feb 14, 2026",
    time: "11:00 AM",
    venue: "Main Auditorium",
    image: "assets/images/esummit_keynote.jpg",
    description: "Keynote talks by unicorn founders sharing lessons on scaling, fundraising, and product-market fit.",
    isUpcoming: false
  },
  {
    id: 105,
    title: "Seed Pitch Arena Final Round",
    category: "past",
    typeLabel: "PAST HIGHLIGHT",
    date: "Jan 12, 2026",
    time: "02:00 PM",
    venue: "Incubation Center",
    image: "assets/images/pitch_competition.jpg",
    description: "Top 10 student founder teams competed for seed capital and 6-month free incubator office space.",
    isUpcoming: false
  },
  {
    id: 106,
    title: "Venture Capital & Angel Investor Panel",
    category: "past",
    typeLabel: "PAST HIGHLIGHT",
    date: "Dec 05, 2025",
    time: "03:00 PM",
    venue: "Conference Hall B",
    image: "https://images.unsplash.com/photo-1475721027785-f74eccf877e2?q=80&w=1200&auto=format&fit=crop",
    description: "Fireside discussion with active venture capital partners on term sheet negotiations and startup valuation.",
    isUpcoming: false
  }
];

let currentEventFilter = 'all';

// --------------------------------------------------------------------------
// 3. INITIALIZE BOTH SECTIONS ON PAGE LOAD
// --------------------------------------------------------------------------
document.addEventListener('DOMContentLoaded', function () {
  renderGallery();
  renderEvents();
});

// Render Section 1: Gallery
function renderGallery() {
  const container = document.getElementById('galleryGrid');
  if (!container) return;

  container.innerHTML = galleryPhotos.map(photo => `
    <div class="photo-card">
      <img src="${photo.imageUrl}" alt="${photo.title}" loading="lazy" />
      <div class="category-badge">${photo.category}</div>
      <div class="photo-caption">${photo.title}</div>
    </div>
  `).join('');
}

// Render Section 2: Events
function renderEvents() {
  const container = document.getElementById('eventsGrid');
  if (!container) return;

  const filtered = eventsData.filter(event => {
    if (currentEventFilter === 'all') return true;
    if (currentEventFilter === 'upcoming') return event.isUpcoming;
    if (currentEventFilter === 'past') return !event.isUpcoming;
    return event.category === currentEventFilter;
  });

  container.innerHTML = filtered.map(event => `
    <div class="photo-card" style="height: auto; min-height: 420px; display: flex; flex-direction: column;">
      <div style="position: relative; height: 220px; width: 100%; overflow: hidden;">
        <img src="${event.image}" alt="${event.title}" style="width: 100%; height: 100%; object-fit: cover;" />
        <div class="category-badge">${event.typeLabel}</div>
      </div>
      <div style="padding: 1.25rem; display: flex; flex-direction: column; flex: 1; background: #FFFFFF; color: #0F172A;">
        <div style="font-size: 0.8rem; font-weight: 700; color: #D97706; margin-bottom: 0.35rem;">
          📅 ${event.date} • ${event.time}
        </div>
        <h3 style="font-family: 'Outfit', sans-serif; font-size: 1.2rem; font-weight: 700; margin-bottom: 0.5rem; line-height: 1.3;">
          ${event.title}
        </h3>
        <p style="font-size: 0.88rem; color: #64748B; margin-bottom: 1.25rem; line-height: 1.5;">
          ${event.description}
        </p>
        <div style="margin-top: auto; padding-top: 0.75rem; border-top: 1px solid #E2E8F0; display: flex; align-items: center; justify-content: space-between;">
          <span style="font-size: 0.78rem; color: #64748B; font-weight: 600;">📍 ${event.venue}</span>
          <button onclick="openEventModal(${event.id})" class="btn-action">
            ${event.isUpcoming ? 'Register Now' : 'View Details'}
          </button>
        </div>
      </div>
    </div>
  `).join('');
}

// Event Filter Tabs Function
function filterEvents(category, btn) {
  currentEventFilter = category;
  document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  renderEvents();
}

// Event Modal Logic
function openEventModal(id) {
  const event = eventsData.find(e => e.id === id);
  if (!event) return;

  const modal = document.getElementById('eventModal');
  const content = document.getElementById('modalContent');

  content.innerHTML = `
    <div style="text-align: left; padding: 0.5rem;">
      <span class="category-badge" style="position: relative; top: 0; left: 0; display: inline-block; margin-bottom: 0.75rem;">
        ${event.typeLabel}
      </span>
      <h2 style="font-family: 'Outfit', sans-serif; font-size: 1.7rem; font-weight: 800; color: #0F172A; margin-bottom: 0.75rem;">
        ${event.title}
      </h2>
      <div style="font-size: 0.88rem; color: #D97706; font-weight: 700; margin-bottom: 1rem;">
        📅 ${event.date} (${event.time})<br>
        📍 Venue: ${event.venue}
      </div>
      <p style="color: #475569; line-height: 1.6; margin-bottom: 1.5rem; font-size: 0.92rem;">
        ${event.description} Join us to network with founders, industry mentors, and passionate peers from Axis Colleges.
      </p>
      ${event.isUpcoming ? `
        <form onsubmit="handleRegistration(event, '${event.title}')" style="background: #F8FAFC; padding: 1.25rem; border-radius: 12px; border: 1px solid #E2E8F0;">
          <h4 style="margin-bottom: 0.75rem; color: #0F172A;">Quick Event Registration</h4>
          <input type="text" placeholder="Your Full Name" required style="width:100%; padding:0.65rem; margin-bottom:0.75rem; border:1px solid #CBD5E1; border-radius:6px; outline:none;" />
          <input type="email" placeholder="Your Email Address" required style="width:100%; padding:0.65rem; margin-bottom:0.75rem; border:1px solid #CBD5E1; border-radius:6px; outline:none;" />
          <button type="submit" class="btn-action" style="width:100%; padding:0.75rem; font-size:0.95rem; justify-content:center;">Confirm Seat Registration</button>
        </form>
      ` : `
        <div style="background: #FEF3C7; color: #92400E; padding: 0.75rem 1rem; border-radius: 8px; font-weight: 600; font-size: 0.88rem;">
          ✓ This event has concluded. Check out our photo gallery for highlights!
        </div>
      `}
    </div>
  `;

  modal.classList.add('active');
}

function closeEventModal() {
  document.getElementById('eventModal').classList.remove('active');
}

function handleRegistration(e, eventTitle) {
  e.preventDefault();
  alert(`🎉 Success! You have registered for "${eventTitle}". Confirmation sent to your email!`);
  closeEventModal();
}
