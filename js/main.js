// @ts-check
import { HeroNMonogram } from "./hero-n-monogram.js?v=3";

const mount = /** @type {HTMLElement | null} */ (document.querySelector("[data-hero-n-monogram]"));
if (mount) {
  const monogram = new HeroNMonogram(mount);
  // handy for poking at states from the console: heroMonogram.setAssembled(true); heroMonogram.setPeek(1)
  Object.assign(window, { heroMonogram: monogram });
}

// Fixed nav: off-white over the crimson hero, blends to read on the light sections below.
const nav = document.querySelector(".topbar");
const hero = document.querySelector(".hero");
function onScroll() {
  if (!nav || !hero) return;
  const navMid = nav.getBoundingClientRect().height / 2;
  nav.classList.toggle("on-light", hero.getBoundingClientRect().bottom <= navMid);
}
addEventListener("scroll", onScroll, { passive: true });
addEventListener("resize", onScroll);
onScroll();
