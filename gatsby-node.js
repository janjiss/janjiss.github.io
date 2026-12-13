const path = require(`path`)
const fs = require(`fs`)
const { createFilePath } = require(`gatsby-source-filesystem`)

const tessPost = "/the-missing-one-percent/"
const evidence = fs.readFileSync(path.resolve("src/components/tess/evidence.html"), "utf8")

exports.onCreateNode = ({ node, getNode, actions }) => {
  const { createNodeField } = actions

  if (node.internal.type === `MarkdownRemark`) {
    const slug =
      node.frontmatter.slug ||
      createFilePath({ node, getNode, basePath: `articles` })
    createNodeField({ node, name: `slug`, value: slug })

    const body = node.internal.content || ""
    const words = (slug === tessPost ? body + "\n" + evidence : body)
      .replace(/<details\b[^>]*>[\s\S]*?<\/details>/gi, "")
      .replace(/<table\b[^>]*>[\s\S]*?<\/table>/gi, "")
      .replace(/<[^>]*>/g, " ")
      .split(/\s+/)
      .filter(Boolean).length
    const minutes = Math.max(1, Math.ceil(words / 230))
    createNodeField({ node, name: `readingTime`, value: `${minutes} min read` })
  }
}

exports.createPages = async ({ graphql, actions, reporter }) => {
  const { createPage } = actions

  const result = await graphql(`
    {
      allMarkdownRemark {
        nodes {
          id
          fields {
            slug
          }
        }
      }
    }
  `)

  if (result.errors) {
    reporter.panicOnBuild(`Error while running GraphQL query.`, result.errors)
    return
  }

  const articleTemplate = path.resolve(`src/templates/article.js`)

  const cname = path.resolve(`CNAME`)
  if (fs.existsSync(cname)) {
    fs.copyFileSync(cname, path.resolve(`public/CNAME`))
  }

  result.data.allMarkdownRemark.nodes.forEach(node => {
    createPage({
      path: node.fields.slug,
      component: articleTemplate,
      context: {
        id: node.id,
        tess: node.fields.slug === tessPost ? {
          evidence,
          files: require("./src/components/tess/files.json"),
          mast: require("./src/components/tess/observations.json").mast,
        } : null,
      },
    })
  })
}
