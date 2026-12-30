document.documentElement.classList.add("reveal-ready");

const appLinks = document.querySelectorAll("[data-app-route]");
if (window.location.protocol !== "file:") {
  appLinks.forEach((link) => {
    const destination = new URL(window.location.href);
    destination.search = "";
    destination.hash = "";

    const route = link.dataset.appRoute;
    if (route === "dashboard") {
      destination.searchParams.set("dashboard", "1");
    } else if (route === "login" || route === "signup") {
      destination.searchParams.set("auth", route);
    } else if (route === "demo") {
      destination.searchParams.set("demo", "1");
    }
    link.href = destination.toString();
  });
}

const currentYear = document.getElementById("current-year");
if (currentYear) {
  currentYear.textContent = String(new Date().getFullYear());
}

const menuButton = document.querySelector(".menu-toggle");
const navigation = document.getElementById("primary-navigation");

function setMenuOpen(isOpen) {
  if (!menuButton || !navigation) return;
  menuButton.setAttribute("aria-expanded", String(isOpen));
  menuButton.setAttribute(
    "aria-label",
    isOpen ? "Close navigation menu" : "Open navigation menu",
  );
  navigation.classList.toggle("is-open", isOpen);
}

if (menuButton && navigation) {
  menuButton.addEventListener("click", () => {
    setMenuOpen(menuButton.getAttribute("aria-expanded") !== "true");
  });

  navigation.querySelectorAll('a[href^="#"]').forEach((link) => {
    link.addEventListener("click", () => setMenuOpen(false));
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") setMenuOpen(false);
  });

  document.addEventListener("click", (event) => {
    if (
      menuButton.getAttribute("aria-expanded") === "true" &&
      !navigation.contains(event.target) &&
      !menuButton.contains(event.target)
    ) {
      setMenuOpen(false);
    }
  });
}

const faqTriggers = document.querySelectorAll(".faq-trigger");

function setFaqOpen(trigger, isOpen) {
  const panelId = trigger.getAttribute("aria-controls");
  const panel = panelId ? document.getElementById(panelId) : null;
  if (!panel) return;

  trigger.setAttribute("aria-expanded", String(isOpen));
  panel.classList.toggle("is-open", isOpen);
  panel.setAttribute("aria-hidden", String(!isOpen));
  panel.inert = !isOpen;
}

faqTriggers.forEach((trigger) => {
  trigger.addEventListener("click", () => {
    const shouldOpen = trigger.getAttribute("aria-expanded") !== "true";
    faqTriggers.forEach((otherTrigger) => setFaqOpen(otherTrigger, false));
    setFaqOpen(trigger, shouldOpen);
  });
  setFaqOpen(trigger, trigger.getAttribute("aria-expanded") === "true");
});

const revealItems = document.querySelectorAll(".reveal");
const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

if (reduceMotion || !("IntersectionObserver" in window)) {
  revealItems.forEach((item) => item.classList.add("is-visible"));
} else {
  const revealObserver = new IntersectionObserver(
    (entries, observer) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          observer.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.12, rootMargin: "0px 0px -24px 0px" },
  );

  revealItems.forEach((item) => revealObserver.observe(item));
}
