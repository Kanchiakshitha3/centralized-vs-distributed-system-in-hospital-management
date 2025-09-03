// Placeholder for any global JS. Can be extended for compare chart.
// Example: fetch compare when a special button clicked:
async function fetchCompare(){
  const r = await fetch('/api/compare');
  const j = await r.json();
  return j;
}
