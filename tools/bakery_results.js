// Runs the forest of explorer/bakery.html on the feature sets the slides show.
//     node tools/bakery_results.js > data/bakery-results.json
const { forest, predict, error } = require('../explorer/forest.js');
const { columns, rows } = require('../explorer/bakery-data.js');
const at = name => columns.indexOf(name);
const days = part => rows.filter(r => r[at('part')] === part);
const sales = list => list.map(r => r[at('sales')]);
const [train, valid, test] = ['train', 'valid', 'test'].map(days);

const run = (features, depth, trees) => {
  const X = list => list.map(r => features.map(f => r[at(f)]));
  const model = forest(X(train), sales(train), { depth: depth || Infinity, trees });
  const score = list => +error(X(list).map(x => predict(model, x)), sales(list)).toFixed(1);
  return { features, depth, trees, train: score(train), valid: score(valid), test: score(test) };
};
const ALL = ['weekday', 'month', 'holiday', 'school', 'promotion', 'temp', 'rain', 'lastweek', 'recent'];
const sets = [['temp'], ['temp', 'rain'], ['weekday'], ['weekday', 'holiday'], ['weekday', 'holiday', 'lastweek'],
  ['weekday', 'holiday', 'recent'], ['weekday', 'holiday', 'recent', 'temp', 'rain'], ALL];
const mean = sales(train).reduce((a, b) => a + b, 0) / train.length;
const simple = guess => ({ valid: +error(valid.map(guess), sales(valid)).toFixed(1), test: +error(test.map(guess), sales(test)).toFixed(1) });
console.log(JSON.stringify({
  days: { train: train.length, valid: valid.length, test: test.length },
  mean: simple(() => mean), lastweek: simple(r => r[at('lastweek')]),
  sets: sets.map(s => run(s, 0, 100)),
  depths: [1, 2, 3, 4, 6, 8, 0].map(d => run(['weekday', 'holiday', 'recent'], d, 100)),
  trees: [1, 10, 100].map(n => run(ALL, 0, n)),
}, null, 1));
