import assert from 'node:assert/strict';
import {optimize} from 'svgo';
// Bounded fixture exercises selector parsing and applied styles through Astro's SVG optimizer dependency.
const svg='<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100"><style>.test { fill: #f00; } #node > path {stroke:#00f}</style><g id="node"><path class="test" d="M1 1L4 4"/></g></svg>';
const result=optimize(svg,{multipass:true});
assert.ok(result.data.includes('<svg'));
assert.ok(result.data.includes('path'));
assert.ok(result.data.includes('red')||result.data.includes('#f00'));
assert.ok(result.data.includes('#00f')||result.data.includes('blue'));
console.log('PASS patched SVGO CSS selector and path fixture');
