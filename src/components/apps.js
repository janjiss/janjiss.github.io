import * as React from "react"

const apps = [
  {
    name: "BJJ Timer",
    icon: "bjj",
    description: "Rounds for rolling and drills",
    ios: "6831934975",
    android: "dev.janis.bjjtimer",
    web: "https://bjjroundclock.com/",
  },
  {
    name: "Boxing Timer",
    icon: "boxing",
    description: "Sparring and bag work",
    ios: "6844989474",
  },
  {
    name: "Judo Timer",
    icon: "judo",
    description: "Match scoring and randori",
    ios: "6844962632",
  },
  {
    name: "Pirmsskolas.lv",
    icon: "pirmsskolas",
    description: "Learning games in Latvian",
    ios: "6827706683",
    android: "lv.pirmsskolas.app",
    web: "https://pirmsskolas.lv/",
  },
  {
    name: "TwoByTwo",
    icon: "twobytwo",
    description: "US passport and visa photos",
    ios: "6840696808",
    android: "dev.janis.twobytwophoto",
  },
  {
    name: "Haiku Routes",
    icon: "haiku",
    description: "Hiking maps and GPS tracks",
    android: "com.haikuroutes.app",
  },
]

function App({ name, icon, description, ios, android, web }) {
  const links = [
    ["iOS", ios && `https://apps.apple.com/app/id${ios}`],
    ["Android", android && `https://play.google.com/store/apps/details?id=${android}`],
    ["Web", web],
  ].filter(([, url]) => url)

  return (
    <li className="app">
      <img src={`/apps/${icon}.webp`} width="65" height="65" alt="" />
      <div>
        <h3>
          <a href={web || links[0][1]}>{name}</a>
        </h3>
        <p>{description}</p>
        <div className="platforms">
          {links.map(([platform, url]) => (
            <a key={platform} href={url} aria-label={`${name} for ${platform}`}>
              {platform}
            </a>
          ))}
        </div>
      </div>
    </li>
  )
}

export default function Apps() {
  return (
    <ul className="apps">
      {apps.map((app) => (
        <App {...app} key={app.icon} />
      ))}
    </ul>
  )
}
