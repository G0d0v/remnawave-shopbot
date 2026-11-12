const path = require('path');
module.exports = {
  content: [
    path.join(__dirname, '../../webhook_server/templates/**/*.html'),
    path.join(__dirname, '../../webhook_server/static/**/*.js'),
    path.join(__dirname, '../../webhook_server/**/*.py'),
    path.join(__dirname, '*.js'),
  ],
  darkMode: 'class',
  theme: {extend: {
    colors: {primary:'#e5e7eb','background-light':'#f6f8f7','background-dark':'#000000'},
    fontFamily: {display:['Inter','ui-sans-serif','system-ui','Apple Color Emoji','Segoe UI Emoji','sans-serif']},
  }},
  // Some existing templates construct semantic classes from these parts.
  safelist: [{pattern: /^(bg|text|border|ring)-(zinc|gray|white|black|sky|blue|amber|red|rose|purple|violet|cyan)-(50|100|200|300|400|500|600|700|800|900)$/,variants:['hover','focus','dark']}],
};
