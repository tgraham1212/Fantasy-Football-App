/* How Drafts Are Graded at /next/ (history-page 4.14.10.12.1): the link back keeps the shown league. */

import { onShell, withLeague } from "./shell.js?v=__BUILD__";

onShell(() => {
  document.getElementById("sc-back").href = withLeague("history.html?tab=drafts");
  document.body.dataset.gradedReady = "1";
});
