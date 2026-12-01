const d = $input.first().json;
const c = $("Configuracion").first().json;
const now = Date.now();
if (now - d.started_ms > 60000) throw new Error("Execution expired before command");
const parts = new Intl.DateTimeFormat("en-GB", {
  timeZone: "Europe/Madrid",
  hour: "2-digit",
  minute: "2-digit",
  hourCycle: "h23",
}).formatToParts(new Date(now));
const m =
  Number(parts.find((x) => x.type === "hour").value) * 60 + Number(parts.find((x) => x.type === "minute").value);
const day = new Intl.DateTimeFormat("en-US", { timeZone: "Europe/Madrid", weekday: "short" }).format(new Date());
const weekend = day === "Sat" || day === "Sun";
if (!(m >= 1080 || m < (weekend ? 600 : 480))) throw new Error("Outside heating window before command");
if (c.dry_run || (!["production", "trigger"].includes($execution.mode) && !c.manual_commands)) {
  throw new Error("Commands disabled");
}
return [{ json: d }];