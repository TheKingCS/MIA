package com.mia.phone

/**
 * The business app: its own icon and its own window (its own task, so it sits beside MIA in recent apps) on the same
 * MIA engine and data, showing only the business's screens (Zac, 2026-12-10: "it doesn't need to access the entirety
 * of mia, just the business management stuff"). It opens on the Maker Desk; the web frame (web/shell.js
 * businessFrame) sees `window.MIABusinessApp` and draws only the business's pages; a link to any other MIA page is
 * refused here (MainActivity's shouldOverrideUrlLoading asks `allows`). Everything else (the engine, the camera and
 * file picker for photos, the microphone) is MainActivity's, unchanged.
 */
class BusinessActivity : MainActivity() {
    override val businessOnly = true

    /** The `window.MIABusinessApp` marker: its presence is the whole message, so it has nothing to call. */
    object Marker

    companion object {
        /** The business's pages: the Maker Desk, the businesses and each one's dashboard, orders and quotes, Etsy and
         *  the printer, the workshop's recipes and materials, goods labels, and the compliance checklist. */
        private val PAGES = setOf("maker.html", "businesses.html", "biz.html", "business.html", "printer.html",
            "workshop.html", "label.html", "compliance.html")

        /** Whether a path on MIA's own server may open in the business app: one of its pages, or anything that
         *  isn't a page (scripts, styles, pictures, the API). */
        fun allows(path: String): Boolean {
            val name = path.substringAfterLast('/')
            return !name.endsWith(".html") || name in PAGES
        }

        /** What the business app shows before MIA has an account signed in on this phone. */
        const val SIGN_IN_FIRST = "<html><body style='font-family:sans-serif;padding:32px;background:#10171a;color:#e8f1f2'>" +
            "<h2>Sign in to MIA first</h2><p>The business app uses MIA's own sign-in. Open MIA, sign in, then " +
            "come back here.</p></body></html>"
    }
}
