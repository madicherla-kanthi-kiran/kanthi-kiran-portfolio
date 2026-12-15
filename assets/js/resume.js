(function () {
  "use strict";
  document.addEventListener("DOMContentLoaded", function () {
    var printBtn = document.getElementById("printResumeBtn");
    if (printBtn) {
      printBtn.addEventListener("click", function () {
        window.print();
      });
    }
  });
})();
