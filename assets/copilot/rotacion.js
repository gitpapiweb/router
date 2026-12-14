(() => {
  const avatar = document.getElementById("copilot-avatar");
  const gifs = window.PAPIWEB_COPILOT_GIFS;
  const intervalMs = window.PAPIWEB_COPILOT_INTERVAL_MS || 5000;

  if (!avatar || !Array.isArray(gifs) || gifs.length === 0) {
    console.error("No se pudo iniciar la rotación de GIFs de Copilot.");
    return;
  }

  const basePath = new URL(".", document.currentScript.src);
  let index = gifs.indexOf(avatar.dataset.gif);
  if (index < 0) {
    index = 0;
  }

  avatar.src = new URL(gifs[index], basePath).href;

  if (gifs.length < 2) {
    return;
  }

  window.setInterval(() => {
    const nextIndex = (index + 1) % gifs.length;
    const nextGif = gifs[nextIndex];
    const preload = new Image();

    preload.onload = () => {
      avatar.src = preload.src;
      avatar.dataset.gif = nextGif;
      index = nextIndex;
    };
    preload.onerror = () => {
      console.error(`No se pudo cargar el GIF: ${nextGif}`);
      index = nextIndex;
    };
    preload.src = new URL(nextGif, basePath).href;
  }, intervalMs);
})();
