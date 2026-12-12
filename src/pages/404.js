import * as React from "react"
import { Link } from "gatsby"
import Layout from "../components/layout"
import "../styles/article.css"

const NotFoundPage = () => (
  <Layout>
    <div className="article">
      <h1 className="article-title">Page not found</h1>
      <Link to="/">← Back to janis.wtf</Link>
    </div>
  </Layout>
)

export default NotFoundPage

export const Head = () => <title>Not found · janis.wtf</title>
