/* How Trades Are Scored at /next/ (history-page 4.14.9.7.1): the link back keeps the shown league. */

import { onShell, withLeague } from "./shell.js?v=__BUILD__";

onShell(() => {
  document.getElementById("sc-back").href = withLeague("history.html?tab=trades");
  document.body.dataset.scoredReady = "1";
});
