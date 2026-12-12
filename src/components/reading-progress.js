import * as React from "react"

const ReadingProgress = () => {
  const [width, setWidth] = React.useState(0)

  React.useEffect(() => {
    const updateProgress = () => {
      const scrollTop = window.scrollY
      const docHeight = document.documentElement.scrollHeight - window.innerHeight
      setWidth(docHeight > 0 ? Math.max(0, Math.min(100, (scrollTop / docHeight) * 100)) : 0)
    }

    updateProgress()
    window.addEventListener("resize", updateProgress)
    window.addEventListener("scroll", updateProgress, { passive: true })
    return () => {
      window.removeEventListener("scroll", updateProgress)
      window.removeEventListener("resize", updateProgress)
    }
  }, [])

  return <div className="reading-progress" style={{ width: `${width}%` }} />
}

export default ReadingProgress
