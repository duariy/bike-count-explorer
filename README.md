# Bike count explorer

How cold is too cold to bike? Edmonton counts every bike every 15 minutes so I went and looked.

**[Try the bike count explorer](https://duariy.github.io/bike-count-explorer/)**

Drag the temperature and watch the city empty out. The counters that keep their riders stay big and orange. The ones that empty out shrink away.

## What I found

**The cliff is above freezing.** A typical +20 day brings 17,106 bikes past these counters. By freezing it is 3,907. So 77% of riders are gone before the hard part of winter even starts. Most of that drop happens in the ten degrees between +10 and 0. Everything below -10 all the way down to -35 is the last 12% of a warm day.

**Rain costs more than cold does.** A counter sees about 242 bikes on a warm dry day and 137 in real rain. That is a 43% drop. It is bigger than the whole way from +20 down to +10. I only measured this on days of +10 or warmer so the cold is not doing the work.

**Winter riding is commuting.** This is the part I did not expect. The best counters keep 25% of their warm day riders in deep cold. The quietest six keep 1%. The ones that hold up are downtown streets and the roads around the university. The ones that empty out are river valley trails and that includes the busiest summer path of the lot. People ride to work in the cold. They do not ride for fun in it.

So a city that wants to keep people riding through winter should clear the routes people commute on and not the scenic ones.

## The part that was actually hard

The data is 11.2 million rows and most of the work was deciding what not to count.

**A counter that is switched off is not a street with nobody on it.** Counters break and sit dark for weeks and they do it more in winter. Counting those days as zero would have invented a cold weather drop exactly where my question was. So a day only counts if the counter logged a near complete day. That threw out 992 part days. A day the counter ran and saw nobody is kept because that one is real.

**Some counters have never seen a bike.** A few sit on footbridges and park paths and only ever record pedestrians. Every bike reading is zero for years. They are not evidence that nobody cycles there so they stay out of every total.

**The same counters all the way along.** The city adds counters most years. Adding up whatever was running each day would mix more counters in with more riders. So every total uses one fixed set of 47 counters. Those are the ones with enough warm and cold days to be scored at both ends.

**The weather file has rows dated year 57971.** Those get dropped along with rows that have no reading at all.

## What this cannot tell you

Cold and route type go together here but this cannot show that one causes the other. The counters that hold up are downtown and around the university which is also where people ride to get somewhere. The weather comes from one station called Edmonton Blatchford so a shower that missed half the city still counts as rain. And a counter only ever sees the people who pass it.

## Built with

- Python for the pipeline and the sums with no libraries outside the standard one
- JavaScript with HTML and CSS for the page and no framework
- [Bike and Pedestrian Counts](https://data.edmonton.ca/Transportation/Bike-and-Pedestrian-Counts-Eco-Counter-/tq23-qn4m) and [daily weather from Environment Canada](https://data.edmonton.ca/Environmental-Services/Weather-Data-Daily-Environment-Canada/s4ws-tdws). Both are City of Edmonton open data and neither needs a key.

The daily totals are worked out by the city servers so only those come down the wire. That keeps the build under a minute instead of pulling 11 million rows.

## Run it

Open `index.html` in a browser. There is nothing to install and the page needs no network because the numbers are already in `data/rides.js`.

```
python3 test_analysis.py        # runs the tests
python3 build/build_rides.py    # pulls fresh data and rewrites data/rides.js
```

## Future improvements

- Use the hourly counts to tell the morning commute from the evening one
- Add snow depth because a cleared path and a buried one are not the same -10
- Check whether the routes that hold up get better winter clearing or were always the commuting ones
- Let people pick one counter and see its own curve

## More projects

This is one of the projects on [my portfolio](https://duariy.github.io/).
