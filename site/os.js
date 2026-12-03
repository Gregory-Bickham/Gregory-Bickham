"use strict";
(() => {
  const modules = ["command","telemetry","archives","craft","terminal","stars","abduction","vault"];
  const $ = id => document.getElementById(id);
  const sections = modules.map($);
  const links = Array.from(document.querySelectorAll("[data-module]"));
  const boot = $("boot"), motion = $("motion"), log = $("terminal-output");
  const number = new Intl.NumberFormat("en-US");
  let snapshot = null;
  let entered = false;
  const preference = matchMedia("(prefers-reduced-motion: reduce)");
  let manualReduce = false;

  function applyMotion() {
    const reduce = preference.matches || manualReduce;
    document.body.dataset.reducedMotion = String(reduce);
    motion.setAttribute("aria-pressed", String(reduce));
    motion.textContent = preference.matches ? "Motion reduced (system)" : reduce ? "Enable motion" : "Reduce motion";
    motion.disabled = preference.matches;
    // SVG image animations cannot be stopped by page CSS. Use a static variant.
    document.querySelectorAll("img[data-animated]").forEach(img => {
      const path = img.dataset.animated;
      img.src = reduce ? path.replace(".svg", "-static.svg") : path;
    });
  }
  document.querySelectorAll("img").forEach(img => {
    const path = img.getAttribute("src");
    if (["assets/craft.svg","assets/profile-calendar.svg","assets/telemetry.svg","assets/terrain.svg","assets/constellation.svg","assets/signatures.svg"].includes(path)) img.dataset.animated = path;
  });
  motion.hidden = false;
  motion.addEventListener("click", () => { manualReduce = !manualReduce; applyMotion(); });
  preference.addEventListener("change", applyMotion);
  applyMotion();

  function moduleFromHash() {
    const hash = location.hash.slice(1);
    return modules.includes(hash) ? hash : "command";
  }
  function display(name, focus = false) {
    if (!modules.includes(name)) name = "command";
    entered = true;
    boot.hidden = true;
    sections.forEach(section => { section.hidden = section.id !== name; });
    links.forEach(link => {
      if (link.dataset.module === name) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    });
    if (focus) $(name + "-title").focus();
  }
  function navigate(name) {
    if (location.hash !== "#" + name) location.hash = name;
    display(name, true);
  }
  const initial = location.hash.slice(1);
  if (modules.includes(initial) || preference.matches) display(moduleFromHash());
  else {
    boot.hidden = false;
    sections.forEach(section => { section.hidden = true; });
  }
  document.querySelector(".skip").addEventListener("click",event=>{event.preventDefault();$("main").focus();});
  $("enter").addEventListener("click", () => navigate("command"));
  $("skip-boot").addEventListener("click", () => navigate("command"));
  window.addEventListener("hashchange", () => {
    if (modules.includes(location.hash.slice(1))) display(moduleFromHash(), true);
    else if (entered && !location.hash) display("command", true);
  });
  document.querySelectorAll('a[href^="#"]').forEach(link => {
    const name = link.getAttribute("href").slice(1);
    if (modules.includes(name)) link.addEventListener("click", event => {
      event.preventDefault();
      navigate(name);
    });
  });

  function safeNumber(n, max) { return Number.isSafeInteger(n) && n >= 0 && n <= max; }
  function iso(value) {
    if (typeof value !== "string" || !/^\d{4}-\d{2}-\d{2}$/.test(value)) return false;
    const d = new Date(value + "T00:00:00Z");
    return !Number.isNaN(d.valueOf()) && d.toISOString().slice(0,10) === value;
  }
  function span(start,end) { return (Date.parse(end)-Date.parse(start))/86400000 + 1; }
  function valid(data) {
    if (!data || data.version !== 1 || !data.profile || !data.public) return false;
    const p=data.profile, r=data.public;
    if (!["ready","disabled","unavailable"].includes(p.state)) return false;
    if (p.state==="ready" && !(iso(p.start)&&iso(p.end)&&span(p.start,p.end)===364&&safeNumber(p.contributions,364000000)&&safeNumber(p.active_days,364)&&safeNumber(p.peak,1000000)&&p.peak<=p.contributions&&p.active_days<=p.contributions&&p.contributions<=p.active_days*p.peak&&((p.contributions===0)===(p.active_days===0)))) return false;
    if (r.state==="ready") return iso(r.start)&&iso(r.end)&&span(r.start,r.end)===364&&safeNumber(r.commits,364000000)&&safeNumber(r.active_days,364)&&r.active_days<=r.commits&&safeNumber(r.repos,1000000);
    return r.state==="unavailable";
  }
  function showSnapshot(data) {
    snapshot = data;
    const p=data?.profile, r=data?.public;
    const values = {
      contributions:p?.state==="ready"?p.contributions:null,
      active_days:p?.state==="ready"?p.active_days:null,
      peak:p?.state==="ready"?p.peak:null,
      public_commits:r?.state==="ready"?r.commits:null,
      public_days:r?.state==="ready"?r.active_days:null,
      public_repos:r?.state==="ready"?r.repos:null
    };
    document.querySelectorAll("[data-stat]").forEach(el => {
      const value=values[el.dataset.stat];
      el.textContent=Number.isSafeInteger(value)?number.format(value):"—";
    });
    const status=p?.state==="ready" ? "Published profile snapshot: "+p.start+" to "+p.end+" UTC. Not real-time; daily refresh." : p?.state==="disabled" ? "Profile calendar mirror disabled. No counts published." : "Profile calendar snapshot unavailable. No counts inferred.";
    document.querySelectorAll("[data-calendar-status]").forEach(el => {el.textContent=status;});
    $("public-status").textContent=r?.state==="ready"?"Public authored-commit snapshot: "+r.start+" to "+r.end+" UTC.":"Public repository snapshot unavailable.";
  }
  fetch("snapshot.json",{credentials:"omit",cache:"no-store",redirect:"error"})
    .then(response => {if(!response.ok)throw Error("unavailable");return response.json();})
    .then(data => {if(!valid(data))throw Error("invalid");showSnapshot(data);})
    .catch(() => showSnapshot(null));

  function append(text) {
    const p=document.createElement("p");
    p.textContent=text;
    log.append(p);
    while(log.children.length>100)log.firstElementChild.remove();
    log.scrollTop=log.scrollHeight;
  }
  const commands = {
    help: () => "help | status | telemetry | archive | craft | stars | abduct | signal | clear\nCommand modules standing by.",
    status: () => "[OK] Command interface operational. Local console ready.",
    telemetry: () => snapshot?.profile?.state==="ready" ? number.format(snapshot.profile.contributions)+" published profile contributions over "+snapshot.profile.start+" to "+snapshot.profile.end+" UTC." : "Profile snapshot unavailable or disabled.",
    archive: () => {navigate("archives");return "Research archive opened.";},
    craft: () => {navigate("craft");return "Craft systems opened.";},
    stars: () => {navigate("stars");return "Star navigation opened.";},
    abduct: () => {navigate("abduction");return "Flight simulator opened.";},
    blackvault: () => {window.dispatchEvent(new CustomEvent("fc-vault-discovery",{detail:"terminal"}));navigate("vault");return "BLACK VAULT // UPLINK ESTABLISHED";},
    intercept: () => "BV-007 // Four transmissions await. The archive name is your command.",
    signal: () => "INTERCEPTED SIGNAL // 004\nTHE TECHNOLOGY IS OUT THERE.",
    clear: () => {log.replaceChildren();return "[OK] Console cleared.";}
  };
  function execute(raw) {
    const command=raw.trim().toLowerCase();
    if(!command)return;
    append("> "+raw.slice(0,80));
    const action=Object.hasOwn(commands,command)?commands[command]:null;
    append(action?action():"Unknown command. Type help.");
  }
  $("terminal-form").hidden=false;
  $("terminal-shortcuts").hidden=false;
  $("terminal-form").addEventListener("submit",event=>{
    event.preventDefault();
    const input=$("terminal-input");
    execute(input.value);
    input.value="";
  });
  document.querySelectorAll("[data-command]").forEach(button=>button.addEventListener("click",()=>execute(button.dataset.command)));
})();
