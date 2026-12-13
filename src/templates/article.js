import * as React from "react"
import { graphql } from "gatsby"
import Layout from "../components/layout"
import TessEvidence from "../components/tess"
import ReadingProgress from "../components/reading-progress"
import "../styles/article.css"

const ArticleTemplate = ({ data, pageContext }) => {
  const { tess } = pageContext
  const post = data.markdownRemark
  const title = post.frontmatter.title
  const date = post.frontmatter.date
  const readingTime = post.fields.readingTime
  const authorName = data.site.siteMetadata.author.name

  return (
    <Layout>
      <ReadingProgress />
      <article className={tess ? "article with-evidence" : "article"}>
        <header className="article-header">
          {title && <h1 className="article-title">{title}</h1>}
          <div className="article-meta">
            <span className="article-author">{authorName}</span>
            <span className="article-meta-sep">/</span>
            {date && <time className="article-date">{date}</time>}
            {readingTime && (
              <>
                <span className="article-meta-sep">/</span>
                <span className="article-reading-time">{readingTime}</span>
              </>
            )}
          </div>
        </header>
        <div className="article-body" dangerouslySetInnerHTML={{ __html: post.html }} />
        {tess && <TessEvidence {...tess} />}
        <footer className="article-footer">
          <a href="/#thoughts">← Back to Thoughts</a>
        </footer>
      </article>
    </Layout>
  )
}

export default ArticleTemplate

export const query = graphql`
  query ($id: String!) {
    site {
      siteMetadata {
        author {
          name
        }
        siteUrl
        title
        description
      }
    }
    markdownRemark(id: { eq: $id }) {
      html
      excerpt(pruneLength: 160)
      fields {
        slug
        readingTime
      }
      frontmatter {
        title
        summary
        cover
        date(formatString: "MMMM D, YYYY")
      }
    }
  }
`

export const Head = ({ data }) => {
  const post = data.markdownRemark
  const site = data.site.siteMetadata
  const title = post.frontmatter.title
    ? `${post.frontmatter.title} · ${site.title}`
    : site.title
  const description = post.frontmatter.summary || post.excerpt || site.description
  const cover = post.frontmatter.cover
  const url = `${site.siteUrl}${post.fields.slug.replace(/\/?$/, "/")}`

  return (
    <>
      <title>{title}</title>
      <link rel="canonical" href={url} />
      <meta name="description" content={description} />
      <meta property="og:type" content="article" />
      <meta property="og:title" content={post.frontmatter.title || site.title} />
      <meta property="og:description" content={description} />
      <meta property="og:url" content={url} />
      <meta property="og:site_name" content={site.title} />
      {cover && <meta property="og:image" content={site.siteUrl + cover} />}
      <meta name="twitter:card" content={cover ? "summary_large_image" : "summary"} />
      <meta name="twitter:title" content={post.frontmatter.title || site.title} />
      <meta name="twitter:description" content={description} />
    </>
  )
}
