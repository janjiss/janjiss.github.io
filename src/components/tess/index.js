import * as React from "react"
import "../../styles/tess.css"

const base = "/the-missing-one-percent/report/"

function Resources({ files, mast }) {
  const groups = new Map()
  files.forEach(file => {
    if (!groups.has(file.group)) groups.set(file.group, [])
    groups.get(file.group).push(file)
  })
  const downloads = [...groups].map(([title, rows]) => ({
    title,
    rows,
    id: "files-" + rows[0].path.split("/").at(-2),
  }))
  const cutout = "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=335.349583800419&dec=-55.8374378147405&y=15&x=15&units=px&sector="
  const sources = [
    ...mast.map(({ uri, product, author, mission }) => [
      "https://mast.stsci.edu/api/v0.1/Download/file?uri=" + uri,
      product,
      author + (product.includes("_tp") ? " target pixel file" : " light curve") +
        ", " + mission.replace("TESS ", "").toLowerCase(),
    ]),
    ...[68, 95, 102, 103, 104, 105].map(sector => [
      cutout + sector,
      "TESScut 15×15 pixel cutout, sector " + sector,
      "Full-frame images used for photometry and difference images (ZIP, about 50 MB)",
    ]),
    ["https://exofop.ipac.caltech.edu/tess/target.php?id=219329329", "ExoFOP · TIC 219329329", "Catalogue parameters and community follow-up"],
    ["https://gea.esac.esa.int/archive/", "Gaia archive", "Source 6507925182103208960 and its neighbours (query in scripts/05_gaia.py)"],
  ]

  return (
    <section className="block" id="files">
      <h2>Files and code</h2>
      <p className="section-intro">
        All {files.length} files from the analysis, including the measurements behind the charts,
        diagnostic plots and Python scripts. The scripts are numbered in the order they ran.
      </p>
      <nav className="file-contents" aria-label="File groups">
        {downloads.map(({ title, id }) => <a key={id} href={"#" + id}>{title}</a>)}
        <a href="#sources">Original observations</a>
      </nav>
      <div id="table-files">
        {downloads.map(({ title, rows, id }) => (
          <section className="card" key={id} id={id}>
            <h3>{title}</h3>
            <div className="table-wrap">
              <table className="data-table files-table" aria-label={title}>
                <thead>
                  <tr><th scope="col">File</th><th scope="col">Description</th><th scope="col" className="num">Size</th></tr>
                </thead>
                <tbody>
                  {rows.map(file => (
                    <tr key={file.path}>
                      <td><a href={base + file.path}>{file.path}</a></td>
                      <td>{file.desc}</td>
                      <td className="num">{file.size}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        ))}
      </div>
      <section className="card" id="sources">
        <h3>Original observations</h3>
        <p className="caption">These links go directly to the telescope archives and catalogues.</p>
        <div className="table-wrap" id="table-sources">
          <table className="data-table">
            <thead><tr><th scope="col">Source</th><th scope="col">Description</th></tr></thead>
            <tbody>
              {sources.map(([url, name, description]) => (
                <tr key={url}><td><a href={url}>{name}</a></td><td>{description}</td></tr>
              ))}
            </tbody>
          </table>
        </div>
        <h4>Software</h4>
        <p className="caption">
          <a href="https://github.com/stevengiacalone/triceratops">TRICERATOPS</a> 1.1.0 ·{" "}
          <a href="https://github.com/lightkurve/lightkurve">lightkurve</a> ·{" "}
          <a href="https://www.astropy.org">astropy</a> ·{" "}
          <a href="https://astroquery.readthedocs.io">astroquery</a> ·{" "}
          <a href="https://github.com/lkreidberg/batman">batman</a> ·{" "}
          <a href="https://github.com/dfm/emcee">emcee</a> ·{" "}
          <a href="https://github.com/hippke/wotan">wotan</a>
        </p>
      </section>
      <p className="caption">
        TESS observations come from the MAST archive at the Space Telescope Science Institute.
        The analysis compares TESS-SPOC and QLP light curves with independent photometry.
        Additional observations come from the European Space Agency’s Gaia mission and the
        All-Sky Automated Survey for Supernovae (ASAS-SN) Sky Patrol.
      </p>
      <p className="caption">
        Independent analysis prepared with AI assistance, first run on 10 November 2026 and
        updated on 11 November and 7 December 2026. It hasn’t been peer reviewed.
      </p>
    </section>
  )
}

// Keep bookmarks aligned as the plots and computed tables fill the article.
function followFragment(root) {
  const target = document.getElementById(window.location.hash.slice(1))
  if (!target || !root.contains(target)) return
  const details = target.closest("details")
  if (details) details.open = true
  target.scrollIntoView({ behavior: "instant" })
}

export default function TessEvidence({ evidence, files, mast }) {
  const root = React.useRef(null)
  const measurements = React.useRef(null)
  const toast = React.useRef(null)

  React.useEffect(() => {
    const section = root.current
    const plots = measurements.current
    const status = toast.current
    let disposed = false
    let removePlots
    let observer
    let timer
    function copyLink(event) {
      const link = event.target.closest("a.permalink")
      if (!link || !navigator.clipboard) return
      navigator.clipboard.writeText(link.href).then(() => {
        if (disposed) return
        status.textContent = "Link copied"
        status.classList.add("on")
        clearTimeout(timer)
        timer = setTimeout(() => status.classList.remove("on"), 1600)
      }).catch(() => {
        // The link itself still navigates to the section.
      })
    }
    function onHashChange() {
      followFragment(section)
    }
    plots.addEventListener("click", copyLink)
    window.addEventListener("hashchange", onHashChange)
    import("./render").then(async ({ renderMeasurements }) => {
      if (disposed) return
      removePlots = renderMeasurements(plots)
      if (window.ResizeObserver) {
        observer = new ResizeObserver(entries => {
          for (const { target } of entries) {
            if (target.scrollWidth > target.clientWidth) target.tabIndex = 0
            else target.removeAttribute("tabindex")
          }
        })
        section.querySelectorAll(".table-wrap").forEach(element => observer.observe(element))
      }
      await document.fonts.ready
      if (!disposed) followFragment(section)
    })
    return () => {
      disposed = true
      window.removeEventListener("hashchange", onHashChange)
      plots.removeEventListener("click", copyLink)
      clearTimeout(timer)
      observer?.disconnect()
      removePlots?.()
    }
  }, [])

  return (
    <div className="tess" id="evidence" ref={root}>
      <nav className="evidence-nav" aria-label="Study sections">
        <a href="#film">↑ Film</a>
        <a href="#summary">Checks</a>
        <a href="#detection">Signal</a>
        <a href="#on-target">Location</a>
        <a href="#binary">Eclipses</a>
        <a href="#statistics">Statistics</a>
        <a href="#further-checks">Follow-up</a>
        <a href="#gaia-dr4">Gaia</a>
        <a href="#parameters">Parameters</a>
        <a href="#open-issues">Questions</a>
        <a href="#files">Files</a>
      </nav>
      <div ref={measurements} dangerouslySetInnerHTML={{ __html: evidence }} />
      <Resources files={files} mast={mast} />
      <div className="toast" ref={toast} role="status" aria-live="polite" />
    </div>
  )
}
