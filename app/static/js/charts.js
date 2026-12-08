document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("[data-chart]").forEach(el => {
    if (!window.Plotly) { el.textContent = "Chart library unavailable; use the accompanying data tables and API."; return; }
    let labels=[], values=[];
    try { labels=JSON.parse(el.dataset.labels||"[]"); values=JSON.parse(el.dataset.values||"[]"); } catch (_) { el.textContent="Chart data could not be parsed."; return; }
    if (!labels.length) { el.innerHTML='<div class="empty-state">No chart data available for this filter.</div>'; return; }
    const kind=el.dataset.chart==="line"?"scatter":"bar";
    const trace={x:labels,y:values,type:kind,mode:kind==="scatter"?"lines+markers":undefined,
      marker:{color:"#2876d2",line:{width:0}},line:{color:"#2876d2",width:2},
      hovertemplate:"%{x}<br>%{y:,.2f}<extra></extra>"};
    Plotly.newPlot(el,[trace],{margin:{l:48,r:12,t:12,b:48},paper_bgcolor:"rgba(0,0,0,0)",plot_bgcolor:"rgba(0,0,0,0)",
      font:{family:"Inter, system-ui, sans-serif",size:10,color:"#68788b"},xaxis:{gridcolor:"#edf1f5",tickangle:labels.length>12?-35:0},
      yaxis:{gridcolor:"#edf1f5",rangemode:"tozero"},showlegend:false,autosize:true},
      {responsive:true,displayModeBar:false});
  });
});
