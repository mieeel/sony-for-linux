<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128">
  <title>Sony for Linux</title>
  <!-- Camera with Wi-Fi, drawn in the current Omarchy theme's colors. -->
  <defs>
    <linearGradient id="main" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{{ icon_main }}"/>
      <stop offset="1" stop-color="{{ icon_main_end }}"/>
    </linearGradient>
  </defs>
  <rect x="9" y="9" width="110" height="110" rx="27" fill="{{ background }}" stroke="{{ icon_edge }}" stroke-width="2"/>
  <path d="M33 57 H40 C43 57 44 55 46 52 C48 49 50 48 53 48 H65 C68 48 70 49 72 52 C74 55 75 57 78 57 H81 C88 57 92 61 92 68 V91 C92 98 88 102 81 102 H33 C26 102 22 98 22 91 V68 C22 61 26 57 33 57 Z" fill="{{ foreground }}"/>
  <circle cx="80" cy="66" r="3" fill="{{ icon_main }}"/>
  <circle cx="57" cy="79" r="17" fill="{{ background }}"/>
  <circle cx="57" cy="79" r="12" fill="url(#main)"/>
  <circle cx="61" cy="75" r="3.2" fill="{{ background }}"/>
  <g fill="none" stroke="{{ icon_main }}" stroke-width="7" stroke-linecap="round">
    <path d="M76 41 a19 19 0 0 1 19 19"/>
    <path d="M77 25 a35 35 0 0 1 34 34" opacity="0.6"/>
  </g>
</svg>
