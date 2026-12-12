import * as React from "react"
import { graphql, Link } from "gatsby"
import Layout from "../components/layout"
import Apps from "../components/apps"
import Kuldiga from "../components/kuldiga"
import "../styles/index.css"

const projects = [
  {
    name: "Skylane: Neo Rīga",
    url: "https://neoriga.janis.wtf/",
    image: "/projects/skylane.webp",
    srcSet: "/projects/skylane-small.webp 680w, /projects/skylane.webp 1360w",
    alt: "A red flying car above the Daugava in the game’s opening scene",
    description:
      "It’s 2149 and you’re a delivery driver with a flying car. Race across Rīga in this browser game.",
  },
  {
    name: "TIC 219329329.01",
    url: "https://tic-219329329.janis.wtf/",
    image: "/projects/transit.svg",
    alt: "TESS observations show a 0.97% dip in brightness lasting about two hours.",
    description:
      "A star dims every 3.48 days. I used TESS and Gaia data to test whether a Jupiter-sized planet could be the cause.",
  },
]

const pixelIcons = {
  Projects: "M1 3h7v1h2v1h8v2H3v8h14V7h2v10H1z",
  Apps: "M2 2h7v7H2zm2 2v3h3V4zm7-2h7v7h-7zm2 2v3h3V4zM2 11h7v7H2zm2 2v3h3v-3zm7-2h7v7h-7zm2 2v3h3v-3z",
  Thoughts:
    "M3 1h10v2h2v2h2v2h1v12H3zm2 2v14h11V8h-5V3zm8 1v2h2V5h-1V4zM7 10h7v2H7zm0 4h5v1H7z",
}

function Heading({ children }) {
  return (
    <h2>
      <svg width="24" height="24" viewBox="0 0 20 20" fill="currentColor" aria-hidden="true">
        <path fillRule="evenodd" d={pixelIcons[children]} />
      </svg>
      {children}
    </h2>
  )
}

function Arrow({ external }) {
  return (
    <svg
      className="arrow"
      width="22"
      height="22"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      aria-hidden="true"
    >
      <path d={external ? "M5 19 19 5M6 5h13v13" : "M2 12h19m-8-8 8 8-8 8"} />
    </svg>
  )
}

function Project({ name, url, image, srcSet, alt, description }) {
  return (
    <a className="project" href={url}>
      <div className="cover">
        <img
          src={image}
          srcSet={srcSet}
          sizes="(max-width: 44rem) calc(100vw - 2.5rem), (max-width: 78rem) 44vw, 33rem"
          width="1360"
          height="680"
          alt={alt}
        />
      </div>
      <h3>
        {name} <Arrow external />
      </h3>
      <p>{description}</p>
    </a>
  )
}

const IndexPage = ({ data }) => {
  const posts = data.allMarkdownRemark.nodes

  return (
    <Layout>
      <div className="intro">
        <div>
          <h1>
            {data.site.siteMetadata.author.name}
            <span aria-hidden="true" />
          </h1>
          <p>
            I’m a software engineer in Kuldīga, Latvia. I build apps, make games, and hunt for
            exoplanets.
          </p>
        </div>
        <Kuldiga />
      </div>

      <section id="projects">
        <Heading>Projects</Heading>
        <div className="projects">
          {projects.map((project) => (
            <Project {...project} key={project.url} />
          ))}
        </div>
      </section>

      <section id="apps">
        <Heading>Apps</Heading>
        <Apps />
      </section>

      <section id="thoughts">
        <div className="thoughts-header">
          <Heading>Thoughts</Heading>
          <a className="feed" href="/rss.xml" aria-label="RSS feed">
            <svg
              width="15"
              height="15"
              viewBox="0 0 16 16"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
              aria-hidden="true"
            >
              <circle cx="3" cy="13" r="1" />
              <path d="M1 7a8 8 0 0 1 8 8M1 2a13 13 0 0 1 13 13" />
            </svg>
            RSS
          </a>
        </div>
        <ul className="posts">
          {posts.map(({ fields, frontmatter }) => (
            <li key={fields.slug}>
              <Link to={fields.slug.replace(/\/?$/, "/")}>
                <h3>{frontmatter.title || fields.slug}</h3>
                <span>
                  {frontmatter.date && (
                    <time dateTime={frontmatter.iso}>{frontmatter.date}</time>
                  )}
                  {fields.readingTime}
                </span>
                <Arrow />
              </Link>
            </li>
          ))}
        </ul>
      </section>
    </Layout>
  )
}

export default IndexPage

export const Head = ({ data }) => {
  const site = data.site.siteMetadata
  const title = `${site.author.name} · ${site.title}`
  return (
    <>
      <title>{title}</title>
      <meta name="description" content={site.description} />
      <link rel="canonical" href={site.siteUrl} />
      <meta property="og:type" content="website" />
      <meta property="og:title" content={title} />
      <meta property="og:description" content={site.description} />
      <meta property="og:url" content={site.siteUrl} />
      <meta property="og:site_name" content={site.title} />
      <meta property="og:image" content={`${site.siteUrl}/social.png`} />
      <meta
        property="og:image:alt"
        content="Kuldīga’s brick bridge across the Venta in pixel art"
      />
      <meta name="twitter:card" content="summary_large_image" />
    </>
  )
}

export const pageQuery = graphql`
  {
    site {
      siteMetadata {
        title
        author {
          name
        }
        description
        siteUrl
      }
    }
    allMarkdownRemark(sort: { frontmatter: { date: DESC } }) {
      nodes {
        fields {
          slug
          readingTime
        }
        frontmatter {
          title
          date(formatString: "MMMM D, YYYY")
          iso: date(formatString: "YYYY-MM-DD")
        }
      }
    }
  }
`
