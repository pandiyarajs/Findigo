// The saved benchmark excludes local reports. A retry uses the current live index.
function evaluation(root, b, compare) {
  if (!b?.qa) {
    root.textContent = "Run evaluate.py and reload to see the scored examples.";
    return;
  }
  const entries = Object.entries(names);
  const pct = v => v == null ? "—" : Math.round(v * 100) + "%";
  const qa = b.qa;
  root.innerHTML = `<div class="evalTitle"><div><small>OFFLINE EVALUATION</small><h2>How well did Findigo do?</h2></div>
    <div class="evalNav"><button data-set="0">Generated · ${b.queries}</button><button data-set="1">Challenge · ${b.challenge.cases.length}</button><button data-set="2">Answers · ${qa.questions}</button></div></div>
    <div id="scores"></div><div id="probe"></div>
    <p>Saved run on ${b.records.toLocaleString("en-US")} simulated reports. Live retries include local additions and never change these scores.</p>`;
  const scores = root.querySelector("#scores"), probe = root.querySelector("#probe");
  function selectSet(n) {
    root.querySelectorAll("[data-set]").forEach((el,i)=>el.setAttribute("aria-pressed",i===n));
    const answering = n === 2;
    const group = [b,b.challenge,qa][n];
    const rows = group.cases;
    if (!answering) {
      scores.innerHTML = `<p>${n===0?"Generated queries share vocabulary with the search rules.":"Separately written descriptions include vague clues and unfamiliar phrasing."} One target per search · Goal ≥ ${pct(b.targets.recall5)} in the top five</p>
      <div class="tableWrap"><table><thead><tr><th>Method</th><th>Top 5 hits</th><th>Recall@5</th><th>MRR@10</th><th>Mean</th><th>p95</th></tr></thead>
      <tbody>${entries.map(([id,name])=>{
        const m = group.metrics[id];
        return `<tr><td>${name}</td><td><div class="meter"><i style="width:${m.recall5*100}%"></i></div>${m.hits} / ${rows.length}</td><td>${pct(m.recall5)}</td><td>${m.mrr10.toFixed(3)}</td><td>${m.ms} ms</td><td>${m.p95_ms} ms</td></tr>`;
      }).join("")}</tbody></table></div>`;
    } else {
      const cards = [
        ["Source support", qa.supported+" / "+qa.answered, "Exact text in cited source · goal ≥ "+pct(b.targets.support)],
        ["Correct answers", qa.correct+" / "+qa.positive, "Expected fact and valid evidence"],
        ["Correct refusals", qa.refused+" / "+qa.negative, "Outside the selected report"],
        ["Search + Q&A", qa.extracts?"Offline":qa.p95_ms+" ms","Warm p95 · budget "+b.targets.p95_ms+" ms"]
      ];
      scores.innerHTML = `<p>Each question uses a known report. ${qa.cited} of ${qa.questions} source references match. ${qa.extracts ? qa.extracts+" offline extracts were excluded from answer credit." : "Refusals are scored separately from quoted answers."}</p><div class="quality">${cards.map(([k,v,h])=>`<div><b>${k}</b><strong>${v}</strong><small>${h}</small></div>`).join("")}</div>`;
    }
    probe.innerHTML = `<div class="caseHead"><label for="caseId">Inspect a case</label><select id="caseId">${rows.map((r,i)=>`<option value="${i}">${i+1}. ${esc(r.query && !answering?r.query:r.question)}</option>`).join("")}</select></div><div id="grade" aria-live="polite"></div>`;
    const sel = probe.querySelector("select"), grade = probe.querySelector("#grade");
    sel.onchange = () => {
      const r = rows[Number(sel.value)];
      if (answering) {
        grade.innerHTML = `<div class="qaGrid"><div><small>EXPECTED · ${esc(r.expected || "Decline")}</small>
        <h3>${esc(r.question)}</h3><p>${esc(r.answer)}</p>
        <b class="${r.passed?"good":"miss"}">${r.passed?"Pass":"Miss"} · ${esc(r.status)}</b> · ${r.ms} ms</div>
        <div><small>SOURCE · ${esc(r.citation)}</small><p>${esc(r.source)}</p>
        <button class="retry">Ask this live →</button></div></div>`;
        grade.querySelector("button").onclick = async () => {
          try {
            const row = await api("reports/"+r.uid);
            items.set(row.id,row);
            detail(row.id);
            $("#ask input").value = r.question;
            $("#ask").requestSubmit();
          } catch(e) { alertUser(e.message); }
        };
      } else {
        const hit = r.ranks.hybrid_reranked > 0 && r.ranks.hybrid_reranked <= 5;
        grade.innerHTML = `<div class="caseMeta"><b>Target · ${esc(r.expected)}</b><b class="${hit?"good":"miss"}">${hit?"Top 5 hit":"Top 5 miss"}</b><button class="retry">Try in live search ↑</button></div>
        <div class="quality">${entries.map(([key,label])=>{
          const rank = r.ranks[key];
          return `<div><small>${label}</small><b>${rank?"Rank "+rank:"Outside top 10"}</b><span>${rank && rank<=5?1:0} hit · RR ${rank?(1/rank).toFixed(2):"0.00"}</span></div>`;
        }).join("")}</div><p>Recall@5 averages the hit scores. MRR@10 averages 1 ÷ rank, with zero credit beyond ten. The last two rows differ only in attribute reranking.</p>`;
        grade.querySelector("button").onclick = () => {
          compare.querySelector("input").value = r.query;
          compare.requestSubmit();
          compare.scrollIntoView({block:"start"});
        };
      }
    };
    sel.onchange();
  }
  root.querySelectorAll("[data-set]").forEach((el,i)=>el.onclick=()=>selectSet(i));
  selectSet(0);
}
