#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


ROOT = Path.cwd()
DATA_PATH = ROOT / "PowerBI_Gender_Dashboard" / "data" / "fund_gender_ranking.csv"
OUT_PATH = ROOT / "PowerBI_Gender_Dashboard" / "demo_interactive.html"


HTML_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Power BI Gender Dashboard Demo</title>
  <style>
    :root {
      --navy-900: #103251;
      --navy-800: #1b4d78;
      --navy-700: #2f6b7c;
      --navy-500: #5f8cb7;
      --surface: rgba(255,255,255,0.95);
      --panel: #ffffff;
      --panel-soft: #f7fbff;
      --border: #d7e2ee;
      --text: #183247;
      --muted: #67809a;
      --green: #7fb069;
      --orange: #d95d39;
      --shadow: 0 18px 45px rgba(16, 50, 81, 0.14);
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: "Aptos", "Segoe UI", sans-serif;
      color: var(--text);
      background:
        linear-gradient(180deg, rgba(20,74,120,0.94), rgba(15,47,78,0.98)),
        radial-gradient(circle at 15% 15%, rgba(255,255,255,0.12), transparent 18%),
        radial-gradient(circle at 85% 75%, rgba(255,255,255,0.10), transparent 16%);
      min-height: 100vh;
    }
    .shell {
      display: grid;
      grid-template-columns: 90px minmax(0, 1fr);
      gap: 18px;
      padding: 18px;
      min-height: 100vh;
    }
    .rail {
      background: linear-gradient(180deg, rgba(255,255,255,0.12), rgba(255,255,255,0.04));
      border: 1px solid rgba(255,255,255,0.18);
      border-radius: 28px;
      display: flex;
      flex-direction: column;
      align-items: center;
      padding: 18px 0;
      gap: 18px;
      box-shadow: var(--shadow);
    }
    .rail .dot {
      width: 46px;
      height: 46px;
      border-radius: 16px;
      display: grid;
      place-items: center;
      color: white;
      background: rgba(255,255,255,0.08);
      border: 1px solid rgba(255,255,255,0.18);
      font-size: 20px;
    }
    .rail .dot.active {
      background: rgba(255,255,255,0.22);
    }
    .dashboard {
      background: linear-gradient(180deg, rgba(255,255,255,0.98), rgba(246,250,255,0.96));
      border-radius: 34px;
      padding: 18px 18px 24px;
      box-shadow: var(--shadow);
      overflow: hidden;
    }
    .header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      padding: 4px 8px 18px;
    }
    .title {
      color: white;
      font-weight: 800;
      font-size: 18px;
      letter-spacing: 0.08em;
      text-transform: uppercase;
    }
    .titlebar {
      margin: -18px -18px 18px;
      padding: 14px 20px 20px;
      background: linear-gradient(180deg, rgba(38,96,150,0.96), rgba(28,76,120,0.96));
    }
    .header-actions {
      display: flex;
      align-items: center;
      gap: 10px;
    }
    .ghost-btn, .solid-btn, select {
      border-radius: 12px;
      border: 1px solid rgba(255,255,255,0.22);
      padding: 10px 12px;
      font-weight: 700;
      font-size: 14px;
    }
    .ghost-btn {
      background: rgba(255,255,255,0.1);
      color: white;
      cursor: pointer;
    }
    .filters {
      display: grid;
      grid-template-columns: repeat(5, minmax(0, 1fr));
      gap: 14px;
      margin-bottom: 16px;
    }
    .filter-card, .kpi, .panel {
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 22px;
      box-shadow: 0 10px 30px rgba(22, 52, 84, 0.06);
    }
    .filter-card {
      padding: 14px 16px;
    }
    .filter-card label {
      display: block;
      font-size: 12px;
      font-weight: 800;
      color: var(--muted);
      letter-spacing: 0.07em;
      text-transform: uppercase;
      margin-bottom: 8px;
    }
    select {
      width: 100%;
      color: var(--text);
      background: var(--panel-soft);
      border: 1px solid var(--border);
    }
    .kpis {
      display: grid;
      grid-template-columns: repeat(6, minmax(0, 1fr));
      gap: 14px;
      margin-bottom: 16px;
    }
    .kpi {
      padding: 18px 18px 16px;
      min-height: 108px;
    }
    .kpi .value {
      font-size: 34px;
      font-weight: 800;
      letter-spacing: -0.03em;
      margin-bottom: 4px;
    }
    .kpi .label {
      color: var(--muted);
      font-size: 14px;
    }
    .grid {
      display: grid;
      grid-template-columns: 1.18fr 1fr 0.82fr;
      gap: 16px;
    }
    .stack {
      display: grid;
      gap: 16px;
    }
    .panel {
      padding: 16px;
    }
    .panel h3 {
      margin: 0 0 6px;
      font-size: 18px;
      line-height: 1.2;
    }
    .subtle {
      color: var(--muted);
      font-size: 13px;
      margin-bottom: 14px;
    }
    .chart-area {
      min-height: 250px;
    }
    .rows {
      display: grid;
      gap: 12px;
    }
    .bar-row {
      display: grid;
      grid-template-columns: 120px 1fr 62px;
      gap: 12px;
      align-items: center;
      font-size: 14px;
    }
    .bar-track {
      height: 26px;
      border-radius: 12px;
      background: linear-gradient(180deg, #edf3f9, #e4ecf5);
      overflow: hidden;
      position: relative;
    }
    .bar-fill {
      height: 100%;
      border-radius: 12px;
      background: linear-gradient(180deg, #5f8cb7, #2f5e88);
      display: flex;
      align-items: center;
      justify-content: flex-end;
      color: white;
      font-size: 12px;
      font-weight: 700;
      padding-right: 10px;
      min-width: 34px;
      transition: width 0.35s ease;
    }
    .compare-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 14px;
    }
    .metric-card {
      padding: 14px;
      border-radius: 18px;
      background: var(--panel-soft);
      border: 1px solid var(--border);
    }
    .metric-title {
      font-weight: 700;
      margin-bottom: 12px;
      font-size: 14px;
    }
    .mini-labels {
      display: flex;
      justify-content: space-between;
      color: var(--muted);
      font-size: 12px;
      margin-bottom: 4px;
    }
    .mini-track {
      height: 12px;
      border-radius: 999px;
      background: #e4ecf5;
      overflow: hidden;
      margin-bottom: 10px;
    }
    .mini-fill-top { height: 100%; background: linear-gradient(90deg, #2f6b7c, #5f8cb7); }
    .mini-fill-rest { height: 100%; background: linear-gradient(90deg, #d95d39, #eba56b); }
    .top5-table {
      width: 100%;
      border-collapse: collapse;
      font-size: 14px;
    }
    .top5-table th, .top5-table td {
      text-align: left;
      padding: 10px 8px;
      border-bottom: 1px solid #e8eef5;
    }
    .top5-table th {
      color: var(--muted);
      font-size: 12px;
      text-transform: uppercase;
      letter-spacing: 0.06em;
    }
    .pill {
      display: inline-block;
      padding: 6px 10px;
      border-radius: 999px;
      background: #edf5fb;
      color: #2f5e88;
      font-weight: 700;
      font-size: 12px;
    }
    .funnel-step {
      display: grid;
      grid-template-columns: 120px 1fr 58px;
      gap: 10px;
      align-items: center;
      margin-bottom: 10px;
    }
    .funnel-track {
      height: 24px;
      background: linear-gradient(180deg, #eef4fa, #e4ecf6);
      border-radius: 12px;
      overflow: hidden;
    }
    .funnel-fill {
      height: 100%;
      background: linear-gradient(90deg, #5b87b0, #2f6b7c);
      color: white;
      display: flex;
      align-items: center;
      justify-content: flex-end;
      padding-right: 10px;
      font-size: 12px;
      font-weight: 700;
    }
    .line-chart {
      position: relative;
      height: 250px;
      border-radius: 18px;
      background: linear-gradient(180deg, #fbfdff, #f4f8fc);
      border: 1px solid var(--border);
      padding: 10px 10px 28px 10px;
    }
    svg { width: 100%; height: 100%; overflow: visible; }
    .legend {
      display: flex;
      gap: 12px;
      flex-wrap: wrap;
      color: var(--muted);
      font-size: 12px;
      margin-top: 10px;
    }
    .legend .swatch {
      width: 10px;
      height: 10px;
      border-radius: 999px;
      display: inline-block;
      margin-right: 6px;
    }
    .footer-note {
      color: var(--muted);
      font-size: 12px;
      margin-top: 10px;
      line-height: 1.5;
    }
    @media (max-width: 1280px) {
      .filters, .kpis, .grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .shell { grid-template-columns: 1fr; }
      .rail { display: none; }
    }
    @media (max-width: 760px) {
      .filters, .kpis, .grid, .compare-grid { grid-template-columns: 1fr; }
      .kpi .value { font-size: 28px; }
      .bar-row, .funnel-step { grid-template-columns: 100px 1fr 52px; }
    }
  </style>
</head>
<body>
  <div class="shell">
    <aside class="rail" aria-hidden="true">
      <div class="dot">i</div>
      <div class="dot active">¤</div>
      <div class="dot">⌕</div>
      <div class="dot">▦</div>
      <div class="dot">↺</div>
    </aside>

    <main class="dashboard">
      <div class="titlebar">
        <div class="header">
          <div class="title">Gender Ranking Analysis | Overview</div>
          <div class="header-actions">
            <button class="ghost-btn" id="sample2021">Try Vintage 2021</button>
            <button class="ghost-btn" id="resetFilters">Reset all filters</button>
          </div>
        </div>
      </div>

      <section class="filters">
        <div class="filter-card">
          <label for="vintageFilter">Vintage</label>
          <select id="vintageFilter"></select>
        </div>
        <div class="filter-card">
          <label for="strategyFilter">Strategy</label>
          <select id="strategyFilter"></select>
        </div>
        <div class="filter-card">
          <label for="mpFilter">Managing Partner Woman</label>
          <select id="mpFilter"></select>
        </div>
        <div class="filter-card">
          <label for="topNFilter">Top Funds Shown</label>
          <select id="topNFilter">
            <option value="5">Top 5</option>
            <option value="10">Top 10</option>
            <option value="15">Top 15</option>
          </select>
        </div>
        <div class="filter-card">
          <label for="sortFilter">Sort Top Funds By</label>
          <select id="sortFilter">
            <option value="gender_index">Gender Index</option>
            <option value="female_partner_ratio">Female Partner Ratio</option>
            <option value="female_investment_ratio">Female Investment Ratio</option>
            <option value="female_employee_ratio">Female Employee Ratio</option>
          </select>
        </div>
      </section>

      <section class="kpis">
        <div class="kpi"><div class="value" id="kpiFunds">0</div><div class="label">Funds in view</div></div>
        <div class="kpi"><div class="value" id="kpiIndex">0</div><div class="label">Average gender index</div></div>
        <div class="kpi"><div class="value" id="kpiEmployees">0%</div><div class="label">Female employee ratio</div></div>
        <div class="kpi"><div class="value" id="kpiPartners">0%</div><div class="label">Female partner ratio</div></div>
        <div class="kpi"><div class="value" id="kpiMP">0%</div><div class="label">Managing partner woman</div></div>
        <div class="kpi"><div class="value" id="kpiVintage">-</div><div class="label">Average vintage</div></div>
      </section>

      <section class="grid">
        <div class="stack">
          <div class="panel">
            <h3>Top Funds by Gender Index</h3>
            <div class="subtle">Filter-aware ranking view with clickable style similar to CRM leaderboard cards.</div>
            <div class="chart-area rows" id="topFundsChart"></div>
          </div>

          <div class="panel">
            <h3>Gender Index by Vintage</h3>
            <div class="subtle">Trend view across fund start years. Use the vintage slicer to isolate any year such as 2021.</div>
            <div class="line-chart">
              <svg id="vintageChart" viewBox="0 0 600 240" preserveAspectRatio="none"></svg>
            </div>
            <div class="legend">
              <span><span class="swatch" style="background:#2f6b7c"></span>Average gender index</span>
              <span><span class="swatch" style="background:#7fb069"></span>Fund count</span>
            </div>
          </div>
        </div>

        <div class="stack">
          <div class="panel">
            <h3>Representation Funnel</h3>
            <div class="subtle">Average representation levels from broad team mix to leadership.</div>
            <div id="funnelChart"></div>
            <div class="footer-note" id="funnelNote"></div>
          </div>

          <div class="panel">
            <h3>Top 5 vs Rest</h3>
            <div class="subtle">Current filtered population split into top set and remainder.</div>
            <div class="compare-grid" id="compareGrid"></div>
          </div>
        </div>

        <div class="stack">
          <div class="panel">
            <h3>Current Top Fund Snapshot</h3>
            <div class="subtle">The top table updates instantly when slicers change.</div>
            <div style="overflow:auto">
              <table class="top5-table">
                <thead>
                  <tr>
                    <th>Rank</th>
                    <th>Fund</th>
                    <th>Strategy</th>
                    <th>Vintage</th>
                    <th>Index</th>
                  </tr>
                </thead>
                <tbody id="top5TableBody"></tbody>
              </table>
            </div>
          </div>

          <div class="panel">
            <h3>Strategy Performance</h3>
            <div class="subtle">Average gender index and counts by strategy in the current filter context.</div>
            <div class="chart-area rows" id="strategyChart"></div>
          </div>

          <div class="panel">
            <h3>Filter Summary</h3>
            <div class="subtle">Active context</div>
            <div id="activeFilters"></div>
            <div class="footer-note">
              Inspired by the CRM-style dashboard layout from ZoomCharts' Power BI example, adapted here for fund gender analysis and local browser interactivity.
            </div>
          </div>
        </div>
      </section>
    </main>
  </div>

  <script>
    const rawData = __DATA__;

    const state = {
      vintage: 'All',
      strategy: 'All',
      mpFlag: 'All',
      topN: 5,
      sortBy: 'gender_index'
    };

    const els = {
      vintageFilter: document.getElementById('vintageFilter'),
      strategyFilter: document.getElementById('strategyFilter'),
      mpFilter: document.getElementById('mpFilter'),
      topNFilter: document.getElementById('topNFilter'),
      sortFilter: document.getElementById('sortFilter'),
      resetFilters: document.getElementById('resetFilters'),
      sample2021: document.getElementById('sample2021'),
      kpiFunds: document.getElementById('kpiFunds'),
      kpiIndex: document.getElementById('kpiIndex'),
      kpiEmployees: document.getElementById('kpiEmployees'),
      kpiPartners: document.getElementById('kpiPartners'),
      kpiMP: document.getElementById('kpiMP'),
      kpiVintage: document.getElementById('kpiVintage'),
      topFundsChart: document.getElementById('topFundsChart'),
      vintageChart: document.getElementById('vintageChart'),
      funnelChart: document.getElementById('funnelChart'),
      funnelNote: document.getElementById('funnelNote'),
      compareGrid: document.getElementById('compareGrid'),
      top5TableBody: document.getElementById('top5TableBody'),
      strategyChart: document.getElementById('strategyChart'),
      activeFilters: document.getElementById('activeFilters')
    };

    function num(value) {
      const n = Number(value);
      return Number.isFinite(n) ? n : null;
    }

    function pct(value, digits = 1) {
      if (value === null || value === undefined || Number.isNaN(value)) return '-';
      return `${(value * 100).toFixed(digits)}%`;
    }

    function fmt(value, digits = 2) {
      if (value === null || value === undefined || Number.isNaN(value)) return '-';
      return Number(value).toFixed(digits);
    }

    function avg(items, field) {
      const values = items.map(d => num(d[field])).filter(v => v !== null);
      if (!values.length) return null;
      return values.reduce((a, b) => a + b, 0) / values.length;
    }

    function populateFilters() {
      const vintages = [...new Set(rawData.map(d => d.Vintage).filter(v => v !== null))].sort((a, b) => a - b);
      const strategies = [...new Set(rawData.map(d => d.Strategy).filter(Boolean))].sort();

      els.vintageFilter.innerHTML = ['<option value="All">All vintages</option>']
        .concat(vintages.map(v => `<option value="${v}">${v}</option>`)).join('');
      els.strategyFilter.innerHTML = ['<option value="All">All strategies</option>']
        .concat(strategies.map(v => `<option value="${v}">${v}</option>`)).join('');
      els.mpFilter.innerHTML = `
        <option value="All">All funds</option>
        <option value="1">Managing partner woman = Yes</option>
        <option value="0">Managing partner woman = No</option>
      `;
    }

    function getFiltered() {
      return rawData.filter(d => {
        if (state.vintage !== 'All' && String(d.Vintage) !== String(state.vintage)) return false;
        if (state.strategy !== 'All' && d.Strategy !== state.strategy) return false;
        if (state.mpFlag !== 'All' && String(d.managing_partner_woman_flag) !== String(state.mpFlag)) return false;
        return true;
      });
    }

    function rankData(items) {
      return [...items].sort((a, b) => {
        const primary = num(b[state.sortBy]) - num(a[state.sortBy]);
        if (primary !== 0) return primary;
        return num(b.gender_index) - num(a.gender_index);
      });
    }

    function renderKpis(items) {
      els.kpiFunds.textContent = items.length;
      els.kpiIndex.textContent = fmt(avg(items, 'gender_index'));
      els.kpiEmployees.textContent = pct(avg(items, 'female_employee_ratio'));
      els.kpiPartners.textContent = pct(avg(items, 'female_partner_ratio'));
      els.kpiMP.textContent = pct(avg(items, 'managing_partner_woman_flag'));
      const avgVintage = avg(items, 'Vintage');
      els.kpiVintage.textContent = avgVintage ? String(Math.round(avgVintage)) : '-';
    }

    function renderTopFunds(items) {
      const ranked = rankData(items).slice(0, state.topN);
      const maxScore = Math.max(...ranked.map(d => num(d.gender_index) || 0), 1);
      els.topFundsChart.innerHTML = ranked.map((d, i) => `
        <div class="bar-row">
          <div><span class="pill">#${i + 1}</span> ${d['Fund ID']}</div>
          <div class="bar-track">
            <div class="bar-fill" style="width:${((num(d.gender_index) / maxScore) * 100).toFixed(1)}%">${fmt(d.gender_index)}</div>
          </div>
          <div>${d.Strategy || '-'}</div>
        </div>
      `).join('') || '<div class="subtle">No funds match the active filters.</div>';

      els.top5TableBody.innerHTML = ranked.slice(0, 5).map((d, i) => `
        <tr>
          <td>${i + 1}</td>
          <td>${d['Fund ID']}</td>
          <td>${d.Strategy || '-'}</td>
          <td>${d.Vintage ?? '-'}</td>
          <td>${fmt(d.gender_index)}</td>
        </tr>
      `).join('') || '<tr><td colspan="5">No rows</td></tr>';
    }

    function renderFunnel(items) {
      const metrics = [
        ['Female employees', avg(items, 'female_employee_ratio')],
        ['Female investment', avg(items, 'female_investment_ratio')],
        ['Female partners', avg(items, 'female_partner_ratio')],
        ['Female IC', avg(items, 'female_ic_ratio')],
        ['MP woman flag', avg(items, 'managing_partner_woman_flag')]
      ];
      els.funnelChart.innerHTML = metrics.map(([label, value]) => `
        <div class="funnel-step">
          <div>${label}</div>
          <div class="funnel-track">
            <div class="funnel-fill" style="width:${Math.max((value || 0) * 100, 4)}%">${pct(value, 0)}</div>
          </div>
          <div>${pct(value, 0)}</div>
        </div>
      `).join('');
      const top = rankData(items)[0];
      els.funnelNote.textContent = top
        ? `Highest fund in current view: ${top['Fund ID']} with gender index ${fmt(top.gender_index)}.`
        : 'No data available for the current filter selection.';
    }

    function renderComparison(items) {
      const ranked = rankData(items);
      const top = ranked.slice(0, Math.min(state.topN, ranked.length));
      const rest = ranked.slice(Math.min(state.topN, ranked.length));
      const cards = [
        ['Gender index', avg(top, 'gender_index') / 100, avg(rest, 'gender_index') / 100],
        ['Female employee ratio', avg(top, 'female_employee_ratio'), avg(rest, 'female_employee_ratio')],
        ['Female investment ratio', avg(top, 'female_investment_ratio'), avg(rest, 'female_investment_ratio')],
        ['Female partner ratio', avg(top, 'female_partner_ratio'), avg(rest, 'female_partner_ratio')]
      ];

      els.compareGrid.innerHTML = cards.map(([label, topVal, restVal]) => `
        <div class="metric-card">
          <div class="metric-title">${label}</div>
          <div class="mini-labels"><span>Top</span><span>${pct(topVal, 1)}</span></div>
          <div class="mini-track"><div class="mini-fill-top" style="width:${Math.max((topVal || 0) * 100, 2)}%"></div></div>
          <div class="mini-labels"><span>Rest</span><span>${rest.length ? pct(restVal, 1) : 'n/a'}</span></div>
          <div class="mini-track"><div class="mini-fill-rest" style="width:${Math.max(((restVal || 0) * 100), 2)}%"></div></div>
        </div>
      `).join('');
    }

    function renderStrategy(items) {
      const grouped = Array.from(items.reduce((map, row) => {
        const key = row.Strategy || 'Unknown';
        if (!map.has(key)) map.set(key, []);
        map.get(key).push(row);
        return map;
      }, new Map()).entries()).map(([strategy, rows]) => ({
        strategy,
        count: rows.length,
        avgIndex: avg(rows, 'gender_index')
      })).sort((a, b) => b.avgIndex - a.avgIndex);

      const maxValue = Math.max(...grouped.map(d => d.avgIndex || 0), 1);
      els.strategyChart.innerHTML = grouped.map(d => `
        <div class="bar-row">
          <div>${d.strategy}</div>
          <div class="bar-track">
            <div class="bar-fill" style="width:${((d.avgIndex / maxValue) * 100).toFixed(1)}%">${fmt(d.avgIndex)}</div>
          </div>
          <div>${d.count}</div>
        </div>
      `).join('') || '<div class="subtle">No strategy data in current view.</div>';
    }

    function renderVintage(items) {
      const byVintage = Array.from(items.reduce((map, row) => {
        const year = row.Vintage;
        if (year === null || year === undefined) return map;
        if (!map.has(year)) map.set(year, []);
        map.get(year).push(row);
        return map;
      }, new Map()).entries())
        .map(([year, rows]) => ({ year, avgIndex: avg(rows, 'gender_index'), count: rows.length }))
        .sort((a, b) => a.year - b.year);

      const svg = els.vintageChart;
      if (!byVintage.length) {
        svg.innerHTML = '<text x="20" y="40" fill="#67809a" font-size="14">No vintage data for current filters.</text>';
        return;
      }
      const width = 600;
      const height = 240;
      const padding = { top: 14, right: 18, bottom: 32, left: 34 };
      const innerW = width - padding.left - padding.right;
      const innerH = height - padding.top - padding.bottom;
      const maxIndex = Math.max(...byVintage.map(d => d.avgIndex || 0), 1);
      const maxCount = Math.max(...byVintage.map(d => d.count), 1);
      const step = byVintage.length > 1 ? innerW / (byVintage.length - 1) : 0;

      const linePts = byVintage.map((d, i) => {
        const x = padding.left + (step * i);
        const y = padding.top + innerH - ((d.avgIndex / maxIndex) * innerH);
        return `${x},${y}`;
      }).join(' ');

      const bars = byVintage.map((d, i) => {
        const x = padding.left + (step * i) - 10;
        const h = (d.count / maxCount) * (innerH * 0.35);
        const y = padding.top + innerH - h;
        return `<rect x="${x}" y="${y}" width="20" height="${h}" rx="8" fill="#7fb069" opacity="0.75"></rect>`;
      }).join('');

      const labels = byVintage.map((d, i) => {
        const x = padding.left + (step * i);
        return `<text x="${x}" y="${height - 8}" text-anchor="middle" font-size="11" fill="#67809a">${d.year}</text>`;
      }).join('');

      const dots = byVintage.map((d, i) => {
        const x = padding.left + (step * i);
        const y = padding.top + innerH - ((d.avgIndex / maxIndex) * innerH);
        return `<circle cx="${x}" cy="${y}" r="4.5" fill="#2f6b7c" stroke="#ffffff" stroke-width="2"></circle>`;
      }).join('');

      svg.innerHTML = `
        <line x1="${padding.left}" y1="${padding.top + innerH}" x2="${width - padding.right}" y2="${padding.top + innerH}" stroke="#d7e2ee"/>
        ${bars}
        <polyline fill="none" stroke="#2f6b7c" stroke-width="3.5" points="${linePts}" />
        ${dots}
        ${labels}
      `;
    }

    function renderActiveFilters(items) {
      const lines = [
        `Vintage: ${state.vintage === 'All' ? 'All vintages' : state.vintage}`,
        `Strategy: ${state.strategy === 'All' ? 'All strategies' : state.strategy}`,
        `Managing partner woman: ${state.mpFlag === 'All' ? 'All funds' : (state.mpFlag === '1' ? 'Yes only' : 'No only')}`,
        `Funds returned: ${items.length}`,
        `Top view size: ${state.topN}`
      ];
      els.activeFilters.innerHTML = lines.map(line => `<div class="subtle">${line}</div>`).join('');
    }

    function refresh() {
      const filtered = getFiltered();
      renderKpis(filtered);
      renderTopFunds(filtered);
      renderFunnel(filtered);
      renderComparison(filtered);
      renderStrategy(filtered);
      renderVintage(filtered);
      renderActiveFilters(filtered);
    }

    function bind() {
      els.vintageFilter.addEventListener('change', e => { state.vintage = e.target.value; refresh(); });
      els.strategyFilter.addEventListener('change', e => { state.strategy = e.target.value; refresh(); });
      els.mpFilter.addEventListener('change', e => { state.mpFlag = e.target.value; refresh(); });
      els.topNFilter.addEventListener('change', e => { state.topN = Number(e.target.value); refresh(); });
      els.sortFilter.addEventListener('change', e => { state.sortBy = e.target.value; refresh(); });
      els.resetFilters.addEventListener('click', () => {
        state.vintage = 'All';
        state.strategy = 'All';
        state.mpFlag = 'All';
        state.topN = 5;
        state.sortBy = 'gender_index';
        els.vintageFilter.value = 'All';
        els.strategyFilter.value = 'All';
        els.mpFilter.value = 'All';
        els.topNFilter.value = '5';
        els.sortFilter.value = 'gender_index';
        refresh();
      });
      els.sample2021.addEventListener('click', () => {
        state.vintage = '2021';
        els.vintageFilter.value = '2021';
        refresh();
      });
    }

    populateFilters();
    bind();
    refresh();
  </script>
</body>
</html>
"""


def main() -> None:
    df = pd.read_csv(DATA_PATH)
    numeric_cols = [
        "Fund ID",
        "fund size (USD)",
        "Vintage",
        "female_employee_ratio",
        "female_investment_ratio",
        "female_partner_ratio",
        "female_ic_ratio",
        "managing_partner_woman_flag",
        "gender_index",
        "rank",
    ]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.where(pd.notnull(df), None)
    records = df.to_dict(orient="records")
    html = HTML_TEMPLATE.replace("__DATA__", json.dumps(records, ensure_ascii=False))
    OUT_PATH.write_text(html, encoding="utf-8")
    print(OUT_PATH.name)


if __name__ == "__main__":
    main()
