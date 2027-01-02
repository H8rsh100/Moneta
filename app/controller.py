"""Page controller: one frame that watches the report for actions.

Streamlit strips inline event handlers from rendered HTML, so clicks
are handled here instead. The frame is same-origin with the page: it
listens on the parent document, and performs the clipboard write with
the legacy copy command, which browsers allow inside a user gesture
even where the async clipboard API is denied to frames (verified: the
API raises NotAllowedError in this frame, execCommand succeeds).

One frame powers every copy button in the report; no per-button
iframes, no inline handlers.
"""

CONTROLLER_HTML = """
<!DOCTYPE html><html><head><meta charset="utf-8"></head><body>
<script>
(function () {
  var page = window.parent;
  if (!page || page === window) return;
  var doc = page.document;

  doc.addEventListener('click', function (event) {
    var target = event.target;
    var btn = target && target.closest
      ? target.closest('[data-moneta-citation]')
      : null;
    if (!btn) return;

    var area = doc.createElement('textarea');
    area.value = btn.getAttribute('data-moneta-citation');
    area.style.position = 'fixed';
    area.style.opacity = '0';
    doc.body.appendChild(area);
    area.select();

    var ok = false;
    try { ok = doc.execCommand('copy'); } catch (err) { ok = false; }
    area.remove();
    if (!ok) return;

    var original = btn.textContent;
    btn.textContent = 'Copied';
    btn.setAttribute('data-state', 'copied');
    page.setTimeout(function () {
      btn.textContent = original;
      btn.removeAttribute('data-state');
    }, 1600);
  });
})();
</script>
</body></html>
"""
