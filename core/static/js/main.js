
  function goSearch() {
    const query = document.getElementById('searchInput').value;
    if(query) {
      window.location.href = 'plants.html?search=' + encodeURIComponent(query);
    }
  }

  const carousel = document.getElementById('heroCarousel');

  carousel.addEventListener('slide.bs.carousel', () => {
    const captions = carousel.querySelectorAll('.carousel-caption h3, .carousel-caption p, .carousel-caption .btn-custom');
    captions.forEach(caption => {
      caption.style.opacity = 0;
      caption.style.transform = 'translateY(30px)';
      caption.style.animation = 'none';
    });
  });

  carousel.addEventListener('slid.bs.carousel', () => {
    const captions = carousel.querySelectorAll('.carousel-caption');
    captions.forEach(caption => {
      const h3 = caption.querySelector('h3');
      const p = caption.querySelector('p');
      const btn = caption.querySelector('.btn-custom');

      if(h3) { h3.style.animation = 'slideInTop 1s forwards'; h3.style.animationDelay = '0.5s'; }
      if(p) { p.style.animation = 'slideInTop 1s forwards'; p.style.animationDelay = '1s'; }
      if(btn) { btn.style.animation = 'slideInTop 1s forwards'; btn.style.animationDelay = '1.5s'; }
    });
  });
// logout
// setTimeout(() => {
//       window.location.href = "login.html";
//     }, 5000);