// Run node dune/build.cjs from the fork root with dependencies installed.
const fs = require('node:fs'),
  path = require('node:path')
const target = path.resolve('dune/build')
fs.mkdirSync(target, { recursive: true })
for (const name of [
  'index.html',
  'motec.bin',
  'chassis.bin',
  'midland.jpg',
  'id5200.png',
  ...fs.readdirSync('dune').filter((f) => f.endsWith('.glb')),
])
  fs.copyFileSync('dune/' + name, target + '/' + name)
for (const dir of ['assets', 'systems']) {
  fs.mkdirSync(target + '/' + dir, { recursive: true })
  for (const file of dir === 'assets'
    ? [
        'frames.glb',
        'structure.glb',
        'suspension.glb',
        'motion.glb',
        'ez36.bin',
        'ez36-tail.bin',
        'front-mount.glb',
      ]
    : [
        'drive10.bin',
        'fuel08.bin',
        'cooling07.bin',
        'exhaust09.bin',
        'electric11.bin',
        'steering06.bin',
      ])
    fs.copyFileSync('dist/' + dir + '/' + file, target + '/' + dir + '/' + file)
}
const audit = process.argv.includes('--audit')
require('esbuild').buildSync({
  define: { __AUDIT__: String(audit) },
  nodePaths: process.env.NODE_PATH?.split(path.delimiter) || [],
  entryPoints: ['dune/show.js'],
  outfile: target + '/dune.js',
  bundle: true,
  minify: true,
})
