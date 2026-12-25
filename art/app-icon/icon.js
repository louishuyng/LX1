// THE APP ICON. The engraved mosquito of the README hero, close, drinking from the floor. Loaded after ../readme/shots.js, whose scene() it borrows.
{
  const end = SHOTS.end;
  const icon = (name, cam, ta, o = {}) => SHOT(name, {
    ...end, core: SHOTS.name.core, rich: () => 1,
    get glsl() { return README.scene([0, -.62, 0], '1.', '', ''); },
    state() { const s = end.state(.1), P = Array(32).fill(0), Q = Array(32).fill(0); P[0] = o.fat ?? 1; P[1] = 9; P[3] = o.nod ?? 0; P[8] = 1; P[9] = 1.08; P[10] = o.lookX ?? .1; P[11] = o.lookY ?? .1; P[13] = -1; P[24] = -1; Q[5] = 9; Q[3] = .10; Q[4] = .8; // the rings at the bite are red
      return { ...s, P, Q, cam, ta, focus: Math.hypot(cam[0] - ta[0], cam[1] - ta[1], cam[2] - ta[2]) - .1, lens: .004, lit: 1 }; },
    words() {}
  });
  icon('icon', [.35, .32, 4.75], [-.52, .15, 0]);
}
