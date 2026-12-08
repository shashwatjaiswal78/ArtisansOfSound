/* Google Analytics 4 and Google Tag Manager for artistbridge.in. Loaded on every page with <script src="/analytics.js" defer>.
   The Tag Manager container (GTM-59786ZPG) holds the Google tag for property G-P7P2M3JD8V and sends page views.
   This file adds these events to the same property:
     whatsapp_click  any link to wa.me (floating button, artist "Book", "Ask for videos" ...)
     phone_click     tel: links
     email_click     mailto: links
     artist_enquiry  the "Enquire about this act" button on an act card: artist_name, artist_format, artist_city, page_path
     select_segment  the homepage enquiry form: wedding | corporate | hotel | other
     generate_lead   the homepage enquiry form: method = whatsapp | email_copy, segment
   These events never include names, phone numbers or message text. */
(function () {
  var ID = 'G-P7P2M3JD8V';
  if (window.__aosGA) return;
  window.__aosGA = true;
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { window.dataLayer.push(arguments); };

  // Google Tag Manager. The 'gtm.js' event is what fires the container's "All Pages" tags.
  // Do not also load gtag.js for ID here, or page views would be counted twice.
  window.dataLayer.push({ 'gtm.start': new Date().getTime(), event: 'gtm.js' });
  var g = document.createElement('script');
  g.async = true;
  g.src = 'https://www.googletagmanager.com/gtm.js?id=GTM-59786ZPG';
  document.head.appendChild(g);

  function ev(name, params) { params = params || {}; params.send_to = ID; try { gtag('event', name, params); } catch (e) {} }
  function label(a) { return ((a.getAttribute('aria-label') || a.textContent || '').replace(/\s+/g, ' ').trim()).slice(0, 80); }

  document.addEventListener('click', function (e) {
    var t = e.target;
    if (!t || !t.closest) return;

    var btn = t.closest('#waBtn, #copyBtn');
    if (btn) {
      if (window.AOS_contactOk && !window.AOS_contactOk()) return;  // form not sent: phone missing or wrong
      var city = document.getElementById('f-city'), seg = document.querySelector('#enqForm input[name="segment"]:checked');
      ev('generate_lead', { method: btn.id === 'waBtn' ? 'whatsapp' : 'email_copy', form: 'homepage_enquiry', segment: seg ? seg.value : 'not_chosen', city: city && city.value ? city.value.trim().slice(0, 40) : '' });
      return;
    }

    var a = t.closest('a[href]');
    if (!a) return;
    var h = a.getAttribute('href') || '';
    var p = { link_text: label(a), page_path: location.pathname };
    if (a.classList.contains('enq') && a.hasAttribute('data-act')) ev('artist_enquiry', { artist_name: a.getAttribute('data-act').slice(0, 80), artist_format: (a.getAttribute('data-format') || '').slice(0, 40), artist_city: (a.getAttribute('data-city') || '').slice(0, 40), page_path: location.pathname });
    if (/^https?:\/\/(wa\.me|api\.whatsapp\.com)\//i.test(h)) ev('whatsapp_click', p);
    else if (/^tel:/i.test(h)) ev('phone_click', p);
    else if (/^mailto:/i.test(h)) ev('email_click', p);
  }, true);
})();
