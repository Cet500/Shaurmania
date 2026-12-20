(() => {
    const viewer = document.querySelector('.product-viewer');
    const track = viewer.querySelector('.product-track');
    const thumbs = Array.from(document.querySelectorAll('.product-thumbs button'));
    let index = 0;
    let drag = null;

    function select(next) {
        index = Math.max(0, Math.min(next, thumbs.length - 1));
        track.style.transform = 'translateX(' + (-100 * index) + '%)';
        thumbs.forEach((button, i) => button.setAttribute('aria-pressed', i === index));
        const row = thumbs[index].parentElement;
        const active = thumbs[index].getBoundingClientRect();
        const bounds = row.getBoundingClientRect();
        if (active.left < bounds.left) row.scrollLeft += active.left - bounds.left;
        if (active.right > bounds.right) row.scrollLeft += active.right - bounds.right;
    }

    thumbs.forEach((button, i) => button.addEventListener('click', () => select(i)));
    viewer.classList.add('swipe-enabled');
    viewer.addEventListener('pointerdown', event => {
        if (!event.isPrimary || event.button !== 0 || drag) return;
        drag = {id: event.pointerId, x: event.clientX, y: event.clientY};
        viewer.setPointerCapture(event.pointerId);
        viewer.classList.add('dragging');
    });

    viewer.addEventListener('pointermove', event => {
        if (drag?.id !== event.pointerId) return;
        const width = viewer.clientWidth;
        const offset = event.clientX - drag.x - index * width;
        const position = Math.max(-(thumbs.length - 1) * width, Math.min(0, offset));
        track.style.transform = 'translateX(' + position + 'px)';
    });

    function finish(event) {
        if (drag?.id !== event.pointerId) return;
        const dx = event.clientX - drag.x;
        const dy = event.clientY - drag.y;
        const swipe = event.type === 'pointerup' && Math.abs(dx) > Math.max(32, Math.abs(dy));
        drag = null;
        viewer.classList.remove('dragging');
        select(swipe ? index - Math.sign(dx) : index);
    }

    viewer.addEventListener('pointerup', finish);
    viewer.addEventListener('lostpointercapture', finish);
})();
