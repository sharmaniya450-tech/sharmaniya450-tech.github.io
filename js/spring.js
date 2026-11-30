// @ts-check
/**
 * Tiny spring physics — same model as Motion / Framer Motion springs
 * (stiffness, damping, mass), integrated at a fixed 240 Hz sub-step so it
 * behaves identically regardless of the display's refresh rate.
 */

/** @typedef {{ stiffness: number, damping: number, mass: number }} SpringConfig */

/** Weighty, deliberate — never bouncy (damping ratio ≈ 0.9). */
export const HERO_SPRING = /** @type {SpringConfig} */ ({ stiffness: 210, damping: 26, mass: 1 });

const SUBSTEP = 1 / 240;
const REST_DELTA = 0.005;
const REST_SPEED = 0.01;

export class Spring {
  /**
   * @param {number} value initial value
   * @param {SpringConfig} [config]
   */
  constructor(value, config = HERO_SPRING) {
    this.value = value;
    this.target = value;
    this.velocity = 0;
    this.config = config;
  }

  /** @param {number} target */
  set(target) {
    this.target = target;
  }

  /**
   * Jump straight to a value (used for reduced motion and first layout).
   * @param {number} value
   */
  jump(value) {
    this.value = this.target = value;
    this.velocity = 0;
  }

  get atRest() {
    return Math.abs(this.target - this.value) < REST_DELTA && Math.abs(this.velocity) < REST_SPEED;
  }

  /** @param {number} dt seconds */
  step(dt) {
    const { stiffness, damping, mass } = this.config;
    let remaining = Math.min(dt, 1 / 20);
    while (remaining > 0) {
      const h = Math.min(SUBSTEP, remaining);
      const force = -stiffness * (this.value - this.target) - damping * this.velocity;
      this.velocity += (force / mass) * h;
      this.value += this.velocity * h;
      remaining -= h;
    }
    if (this.atRest) {
      this.value = this.target;
      this.velocity = 0;
    }
  }
}

/**
 * Drives a set of springs with requestAnimationFrame and calls `render`
 * every frame until all of them settle.
 */
export class SpringGroup {
  /**
   * @param {Record<string, Spring>} springs
   * @param {() => void} render
   */
  constructor(springs, render) {
    this.springs = springs;
    this.render = render;
    /** @type {number | null} */
    this.raf = null;
    this.last = 0;
    this.tick = this.tick.bind(this);
  }

  start() {
    if (this.raf !== null) return;
    this.last = performance.now();
    this.raf = requestAnimationFrame(this.tick);
  }

  /** @param {number} now */
  tick(now) {
    const dt = (now - this.last) / 1000;
    this.last = now;
    let moving = false;
    for (const s of Object.values(this.springs)) {
      s.step(dt);
      if (!s.atRest) moving = true;
    }
    this.render();
    this.raf = moving ? requestAnimationFrame(this.tick) : null;
  }

  /** Snap every spring to its target and render once (reduced motion). */
  settle() {
    for (const s of Object.values(this.springs)) s.jump(s.target);
    if (this.raf !== null) cancelAnimationFrame(this.raf);
    this.raf = null;
    this.render();
  }
}
