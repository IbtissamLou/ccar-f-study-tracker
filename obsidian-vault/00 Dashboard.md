---
tags: [ccarf, dashboard]
---
# CCAR-F Dashboard

Needs the **Dataview** plugin with *JavaScript Queries* enabled. View in reading mode.

## Focus time by domain

```dataviewjs
const rows = dv.pages('"Daily Logs"').file.lists.where(l => l.minutes !== undefined && l.exam === "ccar-f");
const by = {};
for (const r of rows) { const d = r.domain ?? "?"; by[d] = (by[d] ?? 0) + Number(r.minutes); }
const total = Object.values(by).reduce((a, b) => a + b, 0);
dv.table(
  ["Domain", "Minutes", "Hours", "Share"],
  Object.entries(by).sort((a, b) => b[1] - a[1]).map(([d, m]) => [d, m, (m / 60).toFixed(1), total ? Math.round(100 * m / total) + "%" : "-"])
);
dv.paragraph("**Total:** " + (total / 60).toFixed(1) + " h");
```

Exam weights for comparison: D1 27 · D3 20 · D4 20 · D2 18 · D5 15

## Last 14 days

```dataviewjs
dv.table(
  ["Day", "Sessions", "Minutes"],
  dv.pages('"Daily Logs"').sort(p => p.file.name, "desc").limit(14).map(p => [p.file.link, p.sessions ?? 0, p.focus_minutes ?? 0])
);
```

## Focus rating by hour of day

```dataviewjs
const rows = dv.pages('"Daily Logs"').file.lists.where(l => l.minutes !== undefined && l.focus && !isNaN(Number(l.focus)));
const by = {};
for (const r of rows) {
  const h = String(r.start ?? "").split(":")[0];
  if (!h) continue;
  (by[h] ??= []).push(Number(r.focus));
}
dv.table(["Hour", "Avg focus", "Sessions"], Object.entries(by).sort((a, b) => Number(a[0]) - Number(b[0])).map(([h, v]) => [h + ":00", (v.reduce((a, b) => a + b, 0) / v.length).toFixed(1), v.length]));
```

## Weak spots to review

```dataviewjs
const weak = dv.pages('"Daily Logs"').file.lists.where(l => l.capture === "weak");
dv.table(["Day", "Domain", "Note"], weak.map(l => [l.link, l.domain, l.text.replace(/\[[^\]]*::[^\]]*\]/g, "").replace(/#weak/g, "").trim()]));
```

## Concept notes by confidence (lowest first)

```dataview
TABLE domain, step, confidence
FROM "Notes"
WHERE type = "concept"
SORT confidence ASC
```

## Resources

```dataview
TABLE kind, domain, status, rating
FROM "Resources"
SORT status ASC
```

## Latest insights

```dataview
LIST
FROM "Insights"
WHERE type = "insights"
SORT date DESC
LIMIT 5
```
