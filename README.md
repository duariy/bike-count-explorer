# Still Riding

How cold is too cold to bike? Edmonton counts every bike every 15 minutes, so I went and looked.

**[Try Still Riding](https://duariy.github.io/still-riding/)**

Drag the temperature and the city empties out in front of you. The counters that keep their riders stay big and orange. The ones that empty out shrink away.

## What I found

**The cliff is above freezing, not at −30.** A typical +20 day brings 17,106 bikes past these counters. By freezing it's 3,907. So 77% of riders are already gone before the hard part of winter starts, and most of that drop happens in the ten degrees between +10 and 0. Everything below −10, all the way down to −35, is the last 12% of a warm day.

**Rain costs more than cold does.** A counter sees about 242 bikes on a warm dry day and 137 in real rain. That's a 43% drop, which is bigger than the whole way from +20 down to +10. I measured it only on days of +10 or warmer so the cold isn't doing the work.

**Winter riding is commuting.** This is the part I didn't expect. The best counters keep 25% of their warm-day riders in deep cold and the quietest six keep 1%. The ones that hold up are downtown streets and the roads around the university. The ones that empty out are river valley trails, including the busiest summer path of the lot. People ride to work in the cold. They don't ride for fun in it.

If a city wants to keep people riding through winter, that last one has a clear read: clear the routes people commute on, not the scenic ones.

## The part that was actually hard

The data is 11.2 million rows and most of the work was deciding what not to count.

**A counter that's switched off is not a street with nobody on it.** Counters break and sit dark for weeks, and they do it more in winter. Counting those days as zero would have invented a cold-weather drop exactly where my question was. So a day only counts if the counter logged a near-complete day, which threw out 992 part-days. A day the counter ran and saw nobody is kept, because that one is real.

**Some counters have never seen a bike.** Several sit on footbridges and park paths and record pedestrians only. Every bike reading is zero for years. They aren't evidence that nobody cycles there, so they're out of every total.

**The same counters all the way along.** The city adds counters most years. Adding up whatever was running each day would mix "more counters" in with "more riders", so every total uses one fixed set: the 47 counters with enough warm and cold days to be scored at both ends.

**The weather file has rows dated year 57971.** Those are dropped, along with rows with no reading.

## What this can't tell you

Cold and route type go together here, but this can't show that one causes the other. The counters that hold up are downtown and around the university, which is also where people ride to get somewhere rather than for the ride. The weather is one station, Edmonton Blatchford, so a shower that missed half the city still counts as rain. And a counter only sees the people who pass it.

## Built with

- Python for the pipeline and the sums, with no libraries outside the standard one
- JavaScript with HTML and CSS for the page, no framework
- [Bike and Pedestrian Counts (Eco Counter)](https://data.edmonton.ca/Transportation/Bike-and-Pedestrian-Counts-Eco-Counter-/tq23-qn4m) and [Environment Canada daily weather](https://data.edmonton.ca/Environmental-Services/Weather-Data-Daily-Environment-Canada/s4ws-tdws), both City of Edmonton open data and neither needing a key

The daily totals are worked out by the city's servers so only those come down the wire, which keeps the build under a minute instead of pulling 11 million rows.

## Run it

Open `index.html` in a browser. There's nothing to install and the page needs no network: the numbers are already in `data/rides.js`.

```
python3 test_analysis.py        # runs the tests
python3 build/build_rides.py    # pulls fresh data and rewrites data/rides.js
```

## Future improvements

- Use the hourly counts to separate the morning commute from the evening one
- Add snow depth, since a cleared path and a buried one are not the same −10
- Check whether the routes that hold up got better winter clearing, or were always the commuting ones
- Let people pick a counter and see its own curve

## More projects

This is one of the projects on [my portfolio](https://duariy.github.io/).
