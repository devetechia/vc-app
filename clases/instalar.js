// instalar.js - Registro del service worker y botón "Instalar la app"
(function () {
    if ('serviceWorker' in navigator) {
        navigator.serviceWorker.register('/sw.js').catch(function () {});
    }

    var caja = document.getElementById('instalarApp');
    var boton = document.getElementById('instalarBoton');
    var pasos = document.getElementById('instalarPasos');
    if (!caja || !boton || !pasos) return;

    // Ya se está usando como app instalada: no se ofrece nada
    if (window.matchMedia('(display-mode: standalone)').matches || navigator.standalone) return;

    var aviso = null;
    var esIOS = /iPad|iPhone|iPod/.test(navigator.userAgent) ||
        (navigator.userAgent.indexOf('Macintosh') > -1 && navigator.maxTouchPoints > 1);

    if (esIOS) caja.hidden = false;

    // Android y ordenador: el navegador avisa cuando la web se puede instalar
    window.addEventListener('beforeinstallprompt', function (e) {
        e.preventDefault();
        aviso = e;
        caja.hidden = false;
    });

    boton.addEventListener('click', function () {
        if (aviso) {
            aviso.prompt();
            aviso = null;
            caja.hidden = true;
        } else if (esIOS) {
            pasos.hidden = !pasos.hidden;
            boton.setAttribute('aria-expanded', String(!pasos.hidden));
        }
    });

    window.addEventListener('appinstalled', function () { caja.hidden = true; });
})();
