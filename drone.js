import * as THREE from "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js";
import { GLTFLoader } from "https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/loaders/GLTFLoader.js";

(() => {
  const stage = document.querySelector(".rq-journey-stage");
  const experience = document.querySelector("#rq-immersive-experience");
  if (!stage || !experience) return;

  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const copy = [
    ["01 — THE ARRIVAL", "Come home<br>to something<br><em>extraordinary.</em>", "Architecture that welcomes you before you even step inside."],
    ["02 — THE WELCOME", "A warmer kind<br>of <em>welcome.</em>", "A considered arrival. A quiet sense of belonging. Every detail in its place."],
    ["03 — THE ASCENT", "A little closer<br>to <em>your world.</em>", "A private transition from the everyday to somewhere entirely yours."],
    ["04 — THE FEELING", "Room to live<br><em>beautifully.</em>", "Light, proportion and comfort — the details that make a place yours."],
    ["05 — YOUR SANCTUARY", "A quieter kind<br>of <em>luxury.</em>", "A private retreat, designed around rest, warmth and the little rituals of home."],
    ["06 — THE HORIZON", "Your life.<br>Your horizon.<br><em>Your place.</em>", "Step onto the balcony and let the world slow down."]
  ];

  const kicker = stage.querySelector(".rq-journey-kicker");
  const heading = stage.querySelector(".rq-experience-copy h1");
  const description = stage.querySelector(".rq-experience-copy p");
  const counter = stage.querySelector(".rq-scene-count");
  const progress = stage.querySelector(".rq-journey-progress span");

  function updateCopy(index) {
    const item = copy[index];
    if (!item) return;
    if (kicker) kicker.textContent = item[0];
    if (heading) heading.innerHTML = item[1];
    if (description) description.textContent = item[2];
    if (counter) counter.innerHTML = `${String(index + 1).padStart(2, "0")} <i>/</i> 06`;
  }

  if (reducedMotion || !window.gsap || !window.ScrollTrigger) {
    experience.classList.add("rq-drone-error");
    console.warn("RealIQ drone: reduced motion or GSAP unavailable; showing static fallback.");
    return;
  }

  const canvas = document.createElement("canvas");
  canvas.className = "rq-drone-canvas";
  canvas.setAttribute("aria-label", "Interactive three-dimensional journey through a luxury residence");
  canvas.setAttribute("role", "img");
  stage.prepend(canvas);

  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({
      canvas,
      antialias: true,
      alpha: false,
      powerPreference: "high-performance"
    });
  } catch (error) {
    experience.classList.add("rq-drone-error");
    console.error("RealIQ drone: WebGL could not be initialized.", error);
    return;
  }

  stage.classList.add("rq-drone-active");

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x9c9a8b);
  scene.fog = new THREE.Fog(0xaaa99d, 38, 105);

  const camera = new THREE.PerspectiveCamera(63, 1, 0.1, 180);
  camera.position.set(0, 2.5, 25);

  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.7));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.15;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  const mat = (color, roughness = 0.8, metalness = 0) =>
    new THREE.MeshStandardMaterial({ color, roughness, metalness });

  const stone = mat(0xb8b2a4);
  const paleStone = mat(0xd4cdbd);
  const darkStone = mat(0x454941);
  const wood = mat(0x74543a);
  const darkWood = mat(0x382d24);
  const bronze = mat(0x98754b, 0.35, 0.7);
  const glass = new THREE.MeshPhysicalMaterial({
    color: 0xa9c1bd, roughness: 0.12, metalness: 0.15,
    transmission: 0.12, transparent: true, opacity: 0.34
  });
  const fabric = mat(0xb6a58b);
  const green = mat(0x425b43);
  const white = mat(0xe8e2d5);

  // Load real Poly Haven GLTF assets without blocking the camera journey.
  const gltfLoader = new GLTFLoader();
  const modelRoot = "/images/models/";

  function loadModel(id, position, targetSize, rotationY = 0) {
    const url = `${modelRoot}${id}/${id}_2k.gltf`;

    gltfLoader.load(
      url,
      (gltf) => {
        const model = gltf.scene;
        model.rotation.y = rotationY;

        model.traverse((object) => {
          if (!object.isMesh) return;
          object.castShadow = true;
          object.receiveShadow = true;

          const materials = Array.isArray(object.material)
            ? object.material
            : [object.material];

          materials.forEach((material) => {
            if (material && material.map) {
              material.map.colorSpace = THREE.SRGBColorSpace;
            }
          });
        });

        // Normalize differently authored asset dimensions.
        const initialBounds = new THREE.Box3().setFromObject(model);
        const initialSize = initialBounds.getSize(new THREE.Vector3());
        const largestDimension = Math.max(initialSize.x, initialSize.y, initialSize.z);

        if (!largestDimension) return;

        model.scale.multiplyScalar(targetSize / largestDimension);

        const scaledBounds = new THREE.Box3().setFromObject(model);
        const center = scaledBounds.getCenter(new THREE.Vector3());

        model.position.set(
          position.x - center.x,
          position.y - scaledBounds.min.y,
          position.z - center.z
        );

        scene.add(model);
        console.info(`RealIQ 3D asset loaded: ${id}`);
      },
      undefined,
      (error) => {
        console.error(`RealIQ 3D asset failed to load: ${id}`, error);
      }
    );
  }

  function box(x, y, z, sx, sy, sz, material, cast = true) {
    const mesh = new THREE.Mesh(
      new THREE.BoxGeometry(sx, sy, sz),
      material
    );
    mesh.position.set(x, y, z);
    mesh.castShadow = cast;
    mesh.receiveShadow = true;
    scene.add(mesh);
    return mesh;
  }

  function cylinder(x, y, z, radius, height, material, segments = 20) {
    const mesh = new THREE.Mesh(
      new THREE.CylinderGeometry(radius, radius, height, segments),
      material
    );
    mesh.position.set(x, y, z);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    scene.add(mesh);
    return mesh;
  }

  function light(x, y, z, color, intensity, distance, size = 0.7) {
    const lamp = new THREE.PointLight(color, intensity, distance, 2);
    lamp.position.set(x, y, z);
    lamp.castShadow = true;
    scene.add(lamp);
    const bulb = new THREE.Mesh(
      new THREE.SphereGeometry(size, 12, 8),
      new THREE.MeshBasicMaterial({ color })
    );
    bulb.position.copy(lamp.position);
    scene.add(bulb);
  }

  // Exterior approach and entrance.
  box(0, -0.35, 0, 20, 0.7, 100, darkStone, false);
  box(0, 7, 9, 19, 14, 1.1, paleStone);
  box(-9.2, 7, 9, 0.6, 14, 2.2, darkStone);
  box(9.2, 7, 9, 0.6, 14, 2.2, darkStone);
  box(0, 13.7, 9, 18, 0.6, 2.2, darkStone);
  box(0, 3.2, 8.35, 5.6, 6.4, 0.22, glass, false);
  box(-2.9, 3.2, 8.2, 0.16, 6.7, 0.35, bronze);
  box(2.9, 3.2, 8.2, 0.16, 6.7, 0.35, bronze);
  box(0, 6.45, 8.2, 6, 0.15, 0.35, bronze);
  for (let i = -2; i <= 2; i++) box(i * 3.4, 4.5, 7.9, 0.24, 9, 0.35, paleStone);

  // Grand gallery: polished floor, tall columns and warm lighting.
  box(0, 0, -3, 17, 0.25, 26, paleStone, false);
  box(-8.4, 3.5, -3, 0.35, 7, 26, stone);
  box(8.4, 3.5, -3, 0.35, 7, 26, stone);
  box(0, 7, -3, 17, 0.35, 26, darkStone);
  for (const z of [4, -2, -8, -13]) {
    for (const x of [-6.8, 6.8]) {
      box(x, 3.4, z, 0.8, 6.8, 0.8, paleStone);
      box(x, 6.9, z, 1.15, 0.22, 1.15, bronze);
    }
    light(0, 6.2, z, 0xffd49b, 32, 13, 0.22);
  }
  for (const x of [-4.2, 4.2]) box(x, 2.2, -3, 0.08, 4.4, 0.08, bronze);

  // Lift shaft and moving elevator cabin.
  box(-2.35, 5.5, -19, 0.25, 11, 6, bronze);
  box(2.35, 5.5, -19, 0.25, 11, 6, bronze);
  box(0, 11, -19, 4.8, 0.25, 6, darkStone);
  box(0, -0.2, -19, 4.8, 0.4, 6, darkStone);
  const elevator = new THREE.Group();
  scene.add(elevator);
  const cabinFloor = new THREE.Mesh(new THREE.BoxGeometry(4.1, 0.16, 5.2), bronze);
  cabinFloor.position.y = -1.35;
  elevator.add(cabinFloor);
  const cabinBack = new THREE.Mesh(new THREE.BoxGeometry(4.1, 4.4, 0.12), darkWood);
  cabinBack.position.set(0, 0.85, -2.5);
  elevator.add(cabinBack);
  for (const x of [-2, 2]) {
    const panel = new THREE.Mesh(new THREE.BoxGeometry(0.12, 4.4, 5.1), bronze);
    panel.position.set(x, 0.85, 0);
    elevator.add(panel);
  }
  const cabinCeiling = new THREE.Mesh(new THREE.BoxGeometry(4.1, 0.12, 5.2), paleStone);
  cabinCeiling.position.y = 3.05;
  elevator.add(cabinCeiling);
  const cabinLight = new THREE.PointLight(0xffd8a3, 18, 9);
  cabinLight.position.set(0, 2.6, 0);
  elevator.add(cabinLight);

  // Upper-level living room.
  box(0, 0, -30, 18, 0.25, 18, wood, false);
  box(-9, 3, -30, 0.3, 6, 18, paleStone);
  box(9, 3, -30, 0.3, 6, 18, paleStone);
  box(0, 6, -30, 18, 0.3, 18, paleStone);
  for (const x of [-5.8, 0, 5.8]) {
    box(x, 2.8, -38.7, 0.12, 5.6, 0.16, bronze);
    box(x, 2.8, -38.7, 0.12, 5.6, 0.16, bronze);
  }
  // Floor-to-ceiling glazing.
  box(0, 2.9, -38.8, 17, 5.7, 0.08, glass, false);
  box(0, 5.8, -38.7, 17, 0.12, 0.16, bronze);
  loadModel("sofa_02", new THREE.Vector3(0, 0, -33), 5.2);
  loadModel("modern_arm_chair_01", new THREE.Vector3(-5.1, 0, -29.5), 2.5, Math.PI / 2);
  loadModel("modern_coffee_table_01", new THREE.Vector3(0, 0, -29), 2.0);
  loadModel("potted_plant_01", new THREE.Vector3(-7, 0, -35.5), 2.4);
  loadModel("potted_plant_01", new THREE.Vector3(7, 0, -35.5), 2.4);
  loadModel("modern_ceiling_lamp_01", new THREE.Vector3(0, 4.7, -30), 1.8);
  light(0, 5.3, -29, 0xffd4a0, 16, 18, 0.2);

  // Bedroom sanctuary, separated by a feature wall and doorway.
  box(0, 0, -46, 18, 0.25, 16, darkWood, false);
  box(-9, 3, -46, 0.3, 6, 16, paleStone);
  box(9, 3, -46, 0.3, 6, 16, paleStone);
  box(0, 6, -46, 18, 0.3, 16, paleStone);
  loadModel("GothicBed_01", new THREE.Vector3(0, 0, -49), 5.4);
  box(-5.8, 1.2, -43, 1.2, 2.4, 0.9, wood);
  box(5.8, 1.2, -43, 1.2, 2.4, 0.9, wood);
  light(0, 5, -47, 0xffd3a1, 12, 15, 0.18);

  // Balcony and sunset horizon.
  box(0, -0.05, -57, 18, 0.2, 12, paleStone, false);
  box(0, 1.1, -62.6, 18, 2.2, 0.12, glass, false);
  box(0, 2.2, -62.6, 18, 0.12, 0.18, bronze);
  for (const x of [-8.5, -4.3, 0, 4.3, 8.5]) {
    box(x, 1.1, -62.6, 0.1, 2.2, 0.18, bronze);
  }
  loadModel("planter_box_01", new THREE.Vector3(-6.5, 0, -59), 2.8);
  loadModel("planter_box_01", new THREE.Vector3(6.5, 0, -59), 2.8);
  loadModel("potted_plant_01", new THREE.Vector3(-6.5, 0, -58.5), 2.2);
  loadModel("potted_plant_01", new THREE.Vector3(6.5, 0, -58.5), 2.2);

  const sunset = new THREE.Mesh(
    new THREE.SphereGeometry(3.2, 32, 24),
    new THREE.MeshBasicMaterial({ color: 0xffa66f })
  );
  sunset.position.set(0, 7, -76);
  scene.add(sunset);
  const skyLight = new THREE.HemisphereLight(0xffd5b0, 0x343c38, 2.1);
  scene.add(skyLight);
  const sunLight = new THREE.DirectionalLight(0xffd2a0, 3.2);
  sunLight.position.set(-8, 15, -35);
  sunLight.castShadow = true;
  sunLight.shadow.mapSize.set(1024, 1024);
  scene.add(sunLight);
  scene.add(new THREE.AmbientLight(0xffffff, 0.65));

  // One continuous path: exterior -> gallery -> elevator -> home -> bedroom -> balcony.
  const points = [
    new THREE.Vector3(0, 2.8, 25),
    new THREE.Vector3(0, 2.8, 15),
    new THREE.Vector3(0, 2.6, 7),
    new THREE.Vector3(0, 2.5, 1),
    new THREE.Vector3(0, 2.5, -7),
    new THREE.Vector3(0, 2.5, -14),
    new THREE.Vector3(0, 2.5, -18),
    new THREE.Vector3(0, 4.5, -18),
    new THREE.Vector3(0, 7.5, -18),
    new THREE.Vector3(0, 9.1, -20),
    new THREE.Vector3(0, 8.8, -25),
    new THREE.Vector3(0, 3.0, -29),
    new THREE.Vector3(0, 2.7, -35),
    new THREE.Vector3(0, 2.7, -41),
    new THREE.Vector3(0, 2.7, -47),
    new THREE.Vector3(0, 2.7, -53),
    new THREE.Vector3(0, 2.7, -59)
  ];
  const path = new THREE.CatmullRomCurve3(points, false, "catmullrom", 0.35);

  const state = { progress: 0 };
  const lookTarget = new THREE.Vector3();

  function render() {
    const p = THREE.MathUtils.clamp(state.progress, 0, 1);
    const position = path.getPointAt(p);
    const tangent = path.getTangentAt(p).normalize();

    camera.position.copy(position);
    lookTarget.copy(position).addScaledVector(tangent, 5);
    camera.lookAt(lookTarget);

    // Keep the elevator cabin moving around the camera during the ascent.
    const liftStart = 0.355;
    const liftEnd = 0.515;
    const liftProgress = THREE.MathUtils.clamp((p - liftStart) / (liftEnd - liftStart), 0, 1);
    const cabinY = THREE.MathUtils.lerp(2.5, 9.1, liftProgress);
    elevator.position.set(0, cabinY, -18);

    renderer.render(scene, camera);
  }

  function resize() {
    const width = stage.clientWidth;
    const height = stage.clientHeight;
    if (!width || !height) return;
    renderer.setSize(width, height, false);
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
    render();
  }

  function updateProgress(p) {
    state.progress = p;
    render();

    const sceneIndex = Math.min(5, Math.floor(p * 6));
    if (stage.dataset.activeScene !== String(sceneIndex)) {
      stage.dataset.activeScene = String(sceneIndex);
      updateCopy(sceneIndex);
    }
    if (progress) progress.style.transform = `scaleX(${p})`;
  }

  window.gsap.registerPlugin(window.ScrollTrigger);
  window.ScrollTrigger.create({
    trigger: stage,
    start: "top top",
    end: () => `+=${Math.round(window.innerHeight * 6)}`,
    pin: true,
    scrub: 1.25,
    anticipatePin: 1,
    invalidateOnRefresh: true,
    onUpdate: self => updateProgress(self.progress),
    onRefresh: self => updateProgress(self.progress)
  });

  const observer = new ResizeObserver(resize);
  observer.observe(stage);
  window.addEventListener("resize", resize, { passive: true });
  window.addEventListener("pagehide", () => observer.disconnect(), { once: true });

  updateCopy(0);
  resize();
  updateProgress(0);
  window.ScrollTrigger.refresh();

  console.info("RealIQ 3D drone walkthrough initialized.");
})();
