import { assemble } from '../anatomy-parts.js'
export async function full(chassis, gear) {
  const ms = await assemble([
    'structure',
    'frames',
    'suspension',
    'motion',
    'front-mount',
    'ez36',
    'drive10',
    'fuel08',
    'cooling07',
    'steering06',
    'exhaust09',
    'electric11',
  ])
  for (const m of ms) {
    const { occurrence: id, system, section } = m.userData
    if (['Body', 'Cabin'].includes(system)) continue
    if (
      id.startsWith('p11.') &&
      !(
        /^(Battery|Engine fuses|Fan & DRL|Starter)$/.test(section) ||
        id.startsWith('p11.Structure.') ||
        /p11.wiring.(charge|battery|starter|engine)/.test(id)
      )
    )
      continue
    if (id.startsWith('structure.ub.apron') || id.includes('quarter.trim'))
      continue
    if (
      id.startsWith('p06.column.') &&
      /steering.wheel.rim|airbag|badge|spoke|controls|switch\.|paddle/.test(id)
    )
      continue
    if (id.startsWith('structure.ub.') && m.material.color) {
      m.material = m.material.clone()
      m.material.color.multiplyScalar(0.31)
    }
    if (id.startsWith('ref.front.LH.') && m.userData.system === 'Wheels') {
      const spare = m.clone()
      spare.rotation.z = Math.PI / 2
      spare.position.set(0.18, 0.27, -2.68)
      gear.add(spare)
    }
    chassis.add(m)
  }
}
