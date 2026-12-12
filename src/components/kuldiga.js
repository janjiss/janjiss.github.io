import * as React from "react"

// Kuldīga from across the Venta. Each SVG unit is one skyline pixel.
export default function Kuldiga() {
  return (
    <svg
      className="kuldiga"
      viewBox="0 0 224 94"
      aria-hidden="true"
      fill="currentColor"
      shapeRendering="crispEdges"
    >
      <defs>
        <g id="house">
          <path d="M0 0v-10h2v-3h2v-3h3v-3h2v3h8v3h2v3h2V0z" />
          <path fill="var(--paper)" d="M3-7h2v3H3zm6 0h2v3H9zm6 0h2v3h-2z" />
        </g>
        <path id="tree" d="M0 0v-7h-5v-2h-2v-8h2v-4h3v-2h6v2h3v4h2v8H7v2H2v7z" />
        <path id="bird" d="M0 0h2v1h1v1h1V1h1V0h2v1H6v1H5v1H2V2H1V1H0z" />
        <path id="arch" fill="var(--paper)" d="M0 0v-5h1v-3h2v-2h3v-1h8v1h3v2h2v3h1v5z" />
      </defs>

      {/* A low sun in the light palette, a crescent at night. */}
      <path
        fill="var(--accent)"
        d="M122 44V32h1v-4h2v-4h3v-3h3v-2h4v-2h5v-1h9v1h5v2h4v2h3v3h3v4h2v4h1v12h-1v4h-2v4h-3v3h-3v2h-4v2h-5v1h-9v-1h-5v-2h-4v-2h-3v-3h-3v-4h-2v-4z"
      />
      <path
        className="night-sky"
        fill="var(--paper)"
        d="M136 22V12h32v27h-2v3h-4v2h-5v1h-7v-1h-4v-2h-3v-2h-3v-3h-2v-4h-1V22z"
      />
      <path fill="var(--paper)" d="M113 38h21v1h-21zm45 8h20v2h-20z" />
      <use href="#bird" x="95" y="24" />
      <use href="#bird" x="105" y="19" />
      <use href="#bird" x="179" y="32" />

      {/* St Catherine's spire, roofs and riverbank */}
      <path d="M59 57V34h-2v-2h2v-3h2v-5h2v-7h1V8h-2V7h2V4h1v3h2v1h-2v9h1v7h2v5h2v3h2v2h-2v7h12v3h2v3h2v10z" />
      <path fill="var(--paper)" d="M60 33h9v1h-9zm2 3h1v5h-1zm4 0h1v5h-1zm-3 9h3v3h-3z" />
      <use href="#tree" x="25" y="63" />
      <use href="#house" x="35" y="58" />
      <use href="#house" x="71" y="59" />
      <use href="#house" x="94" y="62" />
      <use href="#tree" x="192" y="60" />
      <use href="#tree" x="205" y="66" />
      <path d="M3 73v-4h6v-8h4v-4h7v-3h10v3h9v12h144V56h7v-3h5v6h12v5h7v5h7v4z" />

      {/* Seven spans of the old brick bridge */}
      <path d="M24 57h176v16H24z" />
      <path fill="var(--paper)" d="M26 58h172v1H26z" />
      {[30, 54, 78, 102, 126, 150, 174].map((x) => (
        <use key={x} href="#arch" x={x} y="73" />
      ))}

      {/* Venta rapids and reflections */}
      <path d="M16 75h26v1H16zm34 0h37v1H50zm43 0h21v1H93zm87 0h31v1h-31zM29 79h42v1H29zm53 0h16v1H82zm94 0h18v1h-18z" />
      <path
        fill="var(--accent)"
        d="M124 75h42v1h-42zm8 4h24v1h-24zm7 9h17v1h-17zm-6 3h12v1h-12z"
      />
      <path d="M51 83h13v2h-5v1h-2v-1h-6zm16 0h17v1h-3v2h-1v-2H67zm23 0h32v1h-6v2h-2v-2h-13v2h-1v-2H90zm35 0h39v2h-8v-1h-11v1h-2v-1h-18zm43 0h15v1h-15zM74 89h18v1H74zm35 0h11v1h-11z" />
    </svg>
  )
}
