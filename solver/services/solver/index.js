const Cube = require("cubejs");

// Initialize solver tables once.
// This takes a few seconds the first time.
Cube.initSolver();

/**
 * Solve a Rubik's cube from a 54-character facelet string.
 *
 * Format:
 * UUUUUUUUURRRRRRRRRFFFFFFFFFDDDDDDDDDLLLLLLLLLBBBBBBBBB
 *
 * Faces are ordered:
 * U R F D L B
 *
 * @param {string} cubeString
 * @returns {string} solution moves
 */
function solveCube(cubeString) {
  if (typeof cubeString !== "string") {
    throw new Error("Cube state must be a string");
  }

  if (cubeString.length !== 54) {
    throw new Error(
      `Cube string must contain exactly 54 characters. Got ${cubeString.length}`
    );
  }

  const cube = Cube.fromString(cubeString);

  if (cube.isSolved()) {
    return "";
  }

  return cube.solve();
}


// Allow command line usage:
// node solveCube.js "UUUU..."
if (require.main === module) {
  const cubeString = process.argv[2];

  if (!cubeString) {
    console.error(
      "Usage: node solveCube.js <54-character-cube-string>"
    );
    process.exit(1);
  }

  try {
    const solution = solveCube(cubeString);
    console.log(solution || "Already solved");
  } catch (err) {
    console.error(err.message);
    process.exit(1);
  }
}

module.exports = solveCube;
