---
title: "Flying the night shift in Neo Rīga"
slug: "/skylane-neo-riga/"
date: "2026-12-13T08:15:00Z"
summary: "In Skylane you can be at the right address and still be six floors too low. A few details from building a flying-car game over the Daugava."
cover: "/projects/skylane.webp"
---

In [Skylane](https://neoriga.janis.wtf/) you can be at the right address and still be six floors too low. Dinner is getting cold, someone’s waving from a window, and you’ve just flown past them at 200 km/h.

<figure>
  <a href="https://neoriga.janis.wtf/"><img src="/projects/skylane.webp" width="1360" height="680" alt="Play Skylane. A red car hovers above the Daugava at dusk."></a>
  <figcaption><a href="https://neoriga.janis.wtf/">Play Skylane: Neo Rīga 2149</a> in your browser.</figcaption>
</figure>

The idea owes a lot to *Beam Breakers*, a flying-car game from 2002. I wanted to try that kind of driving in a place I know. So I took the street layout of Rīga from [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), kept the river and the bridges, and gave the city another century to grow upwards.

## Under the market

Your first instruction is to find a gate under the Central Market. Follow the Daugava and look below the deck on the river side. It’s a small lesson in reading the map. The arrow can point straight ahead while the entrance slips underneath you.

<figure>
  <a href="/projects/skylane-arrival.webp"><img src="/projects/skylane-arrival.webp" width="1360" height="680" alt="The first flight over the water. The map shows the gate ahead and gives its altitude as 222 metres."></a>
  <figcaption>Tirgus kvartāls, 23:17. The gate is 1.87 km ahead and six metres below the car.</figcaption>
</figure>

The stretch over the water gave me a fun rendering problem. You can see a lot of city from there. Drawing it all a second time for the reflections would be expensive, especially on a phone.

I used a small trick in [the river shader](https://github.com/janjiss/skylane-riga/blob/f0e59aa/presentation/river.js). When the city loads, I draw a map that nobody playing the game ever sees. The red channel stores the distance to the bank. Green and blue mark warm and cool lights along the water. The shader looks up those colours and breaks them up into ripples. Fly low and you can see the lights stretch out across the river.

## Someone’s home

Once you’re on the delivery shift, the GPS gives priority to orders that are still hot. You can take them in any order. That leaves you with a small dilemma whenever you miss a window. Turn around, or let that dinner go cold and save the next one?

There’s a little apartment behind each delivery window. I drew it [in code](https://github.com/janjiss/skylane-riga/blob/f0e59aa/presentation/windows.js). A few rectangles for a bookcase, a pool of yellow light from a lamp, curtains on either side. The person leaning out shares the same skeleton and animations as the pedestrians on the street. Once the delivery arrives, they nod and step back inside.

That nod lasts about half a second. It’s my favourite receipt.

## Try a shift

[Start a flight](https://neoriga.janis.wtf/). On a keyboard, hold **W** for thrust, steer with the left and right arrows, and use the up and down arrows to change altitude. **S** brakes. **F** throws the order. On a phone, steer with your left thumb and release the throttle to coast.

If you miss too many deliveries, **Retry Mission** gives you the same addresses and deadlines to practise on. Or pick **Keep Flying** and go see the city.
