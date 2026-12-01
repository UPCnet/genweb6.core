var carousels = document.querySelectorAll('.template-multiple-carousel:not(.already-loaded)');

carousels.forEach((carousel) => {

    carousel.classList.add("already-loaded");

    var items = carousel.querySelectorAll('.carousel .carousel-item');

    // Cada diapositiva mostra 4 targetes (clons de les següents). Amb menys de
    // 4 resultats, només es clonen les que hi ha: sense targetes repetides.
    const minPerSlide = Math.min(4, items.length);

    items.forEach((el) => {

      let next = el.nextElementSibling;

      for (var i=1; i<minPerSlide; i++) {
        if (!next) {
          next = items[0];
        }

        let cloneChild = next.cloneNode(true);
        el.appendChild(cloneChild.children[0]);
        next = next.nextElementSibling;
      }

    });

});
