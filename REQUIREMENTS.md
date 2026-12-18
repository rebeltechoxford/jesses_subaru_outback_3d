# Business requirements • Outback steering

## Business objective
Give the owner of a February 2010 US-market Subaru Outback 3.6R Limited AWD a way to identify a steering component, understand its connections, check the applicable service drawing and find a replacement before ordering. Use this assembly as the reference for Raven’s local full-car project. The full vehicle is future scope.

## Owner requirements and acceptance criteria
1. **Interactive assembly.** Start on the complete left-hand-drive hydraulic system. Support orbit, tilt, pan, zoom, reset, labels and touch gestures on the hosted site and in a local WebGL viewer. Download a reusable GLB.
2. **Trace the mechanical path.** Show the wheel, column, joints, pinion, rotary valve, rack, assist piston, seals, tie rods, boots and outer ends. Open the housing and a boot so concealed interfaces are visible. Preserve the assembled view.
3. **Trace hydraulic flow.** Distinguish reservoir suction, pump pressure, return and rack transfer lines. Show hose ports, clamps, bracket, O-ring and retainers. Allow black rubber and flow colors. The user should be able to follow the circuit without mistaking the suction hose for the pressure line.
4. **Verify the drive.** Match factory ME-00474 and link the procedure. From the front, follow crank 3 → tensioner 2 → pump 1 → idler 5 → alternator 6 → A/C 4 → crank 3. Each pulley should open the associated catalog listing.
5. **Apply the reservoir standard throughout.** Every component group needs a focused 3D view, identifying features, fitment context, relevant specifications, scale limits, a source link, a direct primary replacement link and access to related parts. Use PBR surfaces for metals, rubber and molded plastic. Photorealism is a visual acceptance target.
6. **Support purchasing.** Search part names, original numbers and supersessions. The key test is finding tank 34630AJ00B by entering 34630AJ00A. Also distinguish cap 34631AG00B, suction hose 34611AJ04A and return hose 34611AJ05A. Link to the seller for confirmation and checkout. Never infer what a previous owner installed from factory fitment alone.
7. **Preserve evidence and scale.** Seek exact dimensions for each component. Show which dimensions come from Subaru and which shapes are reconstructions. Provide service and diagram links at the bottom of the documentation.
8. **Support local ownership.** Keep editable source, dependency lock, generated assets, tests and agent_handoff.md together in GitHub. Exclude the owner’s VIN, private photos, credentials and deployment identifiers from the public repository.

## Current coverage and gaps
- Eight groups cover the wheel, column and joints, accessory drive, pump, reservoir and lines, rack, pinion and linkage. The catalog contains 54 links. It does not enumerate every internal part or fastener. Some items are serviced as assemblies.
- Calibrated geometry includes the 375 mm wheel, the 816.9 mm minimized column (factory tolerance ±1.5 mm) and the nominal 21 × 4 × 1,628 mm belt envelope. The tank holds 0.2 L and the system holds 0.7 L. Capacity does not establish external size.
- The February gearbox listing is 34110AJ032, superseded by 34110AJ035. The rack alone is 34116AJ000. The H6 pump is 34430AJ020, superseded by 34430AJ021. Confirm current fitment, kit contents and availability before buying.
- Open work includes measuring component envelopes, mounting datums, pulley centers, steering gear profiles, hose paths and vehicle placement. The viewer cannot establish fabrication tolerances, steering alignment or safe clearance.
- Automated checks cover model structure, dimensions, catalog lookups and UI state. Desktop and touch rendering, visual fidelity and inspection of the actual installed parts remain open. Safety-critical work requires the complete procedure and appropriate tools.

[Works cited](SOURCES.md)
