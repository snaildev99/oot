const tracks = JSON.parse(document.getElementById("tracks").textContent);
const slider = document.getElementById("frame");
const play = document.getElementById("play");
let timer;

function draw() {
  const f = Number(slider.value);
  document.getElementById("read").value = f;
  for (const [key, track] of Object.entries(tracks)) {
    const [x, y] = track[Math.min(f - 244, track.length - 1)];
    const point = document.getElementById(key);
    point.setAttribute("cx", x);
    point.setAttribute("cy", y);
  }
  const note = document.getElementById("note");
  note.textContent = f === 289 ? "Cruise lands six frames later." :
    f >= 283 ? "Backfill finishes. Cruise is still airborne." :
    f === 282 ? "Cruise crosses in the air. Backfill lands short." :
    "Both runs are approaching the finish.";
  document.querySelector(".plot").setAttribute("aria-label", "Height against distance at frame " + f + ". " + note.textContent);
}

function stop() {
  clearInterval(timer);
  timer = null;
  play.textContent = "Play";
}
slider.addEventListener("input", () => { stop(); draw(); });
play.addEventListener("click", () => {
  if (timer) return stop();
  if (Number(slider.value) >= 283) slider.value = 244;
  draw();
  play.textContent = "Pause";
  timer = setInterval(() => {
    slider.stepUp();
    draw();
    if (slider.value === "289") stop();
  }, 110);
});
