const React = require("react")

exports.onRenderBody = ({ setHeadComponents, setHtmlAttributes }) => {
  setHtmlAttributes({ lang: "en" })
  setHeadComponents([
    React.createElement("link", {
      key: "favicon",
      rel: "icon",
      type: "image/svg+xml",
      href: "/favicon.svg",
    }),
    // Apply the saved palette before the browser paints the page.
    React.createElement("script", {
      key: "theme",
      dangerouslySetInnerHTML: {
        __html: `try { if (localStorage.getItem('theme') === 'dark') document.documentElement.dataset.theme = 'dark' } catch {}`,
      },
    }),
  ])
}
