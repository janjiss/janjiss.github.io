import * as React from "react"
import { Link, useStaticQuery, graphql } from "gatsby"
import "../styles/global.css"
import "../styles/layout.css"

function ThemeToggle() {
  const [dark, setDark] = React.useState(false)

  React.useEffect(() => {
    setDark(document.documentElement.dataset.theme === "dark")
  }, [])

  function toggle() {
    const theme = dark ? "light" : "dark"
    document.documentElement.dataset.theme = theme
    setDark(!dark)
    try {
      localStorage.setItem("theme", theme)
    } catch {
      // The switch still works when storage is disabled.
    }
  }

  return (
    <button
      type="button"
      className="theme-toggle"
      aria-label="Dark mode"
      aria-pressed={dark}
      onClick={toggle}
    >
      <svg width="21" height="21" viewBox="0 0 20 20" fill="currentColor" aria-hidden="true">
        <path
          className="moon"
          d="M7 1h5v2h-2v2H8v6h2v2h6v-2h3v3h-2v2h-2v2H6v-2H4v-2H2V6h2V3h3z"
        />
        <path
          className="sun"
          d="M9 0h2v3H9zM3 2h2v2h1v2H4V5H3zm12 0h2v3h-1v1h-2V4h1zM0 9h3v2H0zm17 0h3v2h-3zM4 14h2v2H5v2H3v-3h1zm10 0h2v1h1v3h-2v-2h-1zm-5 3h2v3H9zM7 5h6v2h2v6h-2v2H7v-2H5V7h2z"
        />
      </svg>
    </button>
  )
}

const Layout = ({ children }) => {
  const { site } = useStaticQuery(graphql`
    query {
      site {
        siteMetadata {
          title
          author {
            name
            url
          }
        }
      }
    }
  `)
  const { title, author } = site.siteMetadata

  return (
    <div className="site-wrapper" id="top">
      <a className="skip" href="#main">
        Skip to content
      </a>
      <header className="site-header">
        <Link to="/" className="site-title" aria-label={title}>
          <img src="/favicon.svg" width="32" height="32" alt="" />
          <span>{title}</span>
        </Link>
        <nav aria-label="Main">
          <a href="/#projects">Projects</a>
          <a href="/#apps">Apps</a>
          <a href="/#thoughts">Thoughts</a>
        </nav>
        <div className="tools">
          <a className="github" href={author.url} aria-label="GitHub">
            <svg
              viewBox="0 0 24 24"
              width="22"
              height="22"
              fill="currentColor"
              aria-hidden="true"
            >
              <path d="M12 .7C5.62.7.45 5.87.45 12.25c0 5.1 3.31 9.43 7.9 10.96.58.1.79-.25.79-.56v-2.16c-3.21.7-3.89-1.36-3.89-1.36-.52-1.34-1.28-1.69-1.28-1.69-1.05-.72.08-.7.08-.7 1.16.08 1.77 1.19 1.77 1.19 1.03 1.77 2.71 1.26 3.37.97.1-.75.41-1.26.74-1.55-2.56-.29-5.26-1.28-5.26-5.7 0-1.26.45-2.29 1.19-3.1-.12-.29-.52-1.46.11-3.05 0 0 .97-.31 3.18 1.18a11.07 11.07 0 0 1 5.78 0c2.21-1.49 3.18-1.18 3.18-1.18.63 1.59.23 2.76.11 3.05.74.81 1.19 1.84 1.19 3.1 0 4.43-2.7 5.4-5.27 5.69.42.36.78 1.06.78 2.14v3.17c0 .31.21.67.79.56a11.56 11.56 0 0 0 7.9-10.96C23.55 5.87 18.38.7 12 .7Z" />
            </svg>
          </a>
          <ThemeToggle />
        </div>
      </header>
      <main className="site-main" id="main">
        {children}
      </main>
      <footer className="site-footer">
        <span>
          © {new Date().getFullYear()} <a href={author.url}>{author.name}</a>
        </span>
        <a href="#top">Back to top ↑</a>
      </footer>
    </div>
  )
}

export default Layout
