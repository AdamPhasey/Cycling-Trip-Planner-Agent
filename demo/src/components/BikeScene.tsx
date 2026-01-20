import { useRef, useMemo } from 'react'
import { Canvas, useFrame, extend } from '@react-three/fiber'
import { Float, Trail, MeshDistortMaterial } from '@react-three/drei'
import * as THREE from 'three'

extend({ Line_: THREE.Line })

function BikeWheel({ position = [0, 0, 0] as [number, number, number], scale = 1 }) {
  const wheelRef = useRef<THREE.Group>(null)
  const innerRef = useRef<THREE.Mesh>(null)

  useFrame(() => {
    if (wheelRef.current) {
      wheelRef.current.rotation.z -= 0.02
    }
    if (innerRef.current) {
      innerRef.current.rotation.z += 0.01
    }
  })

  const spokeCount = 16
  const spokes = useMemo(() => {
    return Array.from({ length: spokeCount }, (_, i) => {
      const angle = (i / spokeCount) * Math.PI * 2
      return { angle }
    })
  }, [])

  return (
    <group position={position} scale={scale}>
      <group ref={wheelRef}>
        {/* Outer rim */}
        <mesh>
          <torusGeometry args={[2, 0.08, 16, 100]} />
          <meshStandardMaterial
            color="#00d4aa"
            metalness={0.8}
            roughness={0.2}
            emissive="#00d4aa"
            emissiveIntensity={0.3}
          />
        </mesh>

        {/* Inner rim */}
        <mesh>
          <torusGeometry args={[1.85, 0.04, 16, 100]} />
          <meshStandardMaterial
            color="#6c5ce7"
            metalness={0.9}
            roughness={0.1}
            emissive="#6c5ce7"
            emissiveIntensity={0.2}
          />
        </mesh>

        {/* Spokes */}
        {spokes.map((spoke, i) => (
          <mesh
            key={i}
            position={[
              Math.cos(spoke.angle) * 0.95,
              Math.sin(spoke.angle) * 0.95,
              0
            ]}
            rotation={[0, 0, spoke.angle]}
          >
            <boxGeometry args={[1.7, 0.02, 0.02]} />
            <meshStandardMaterial
              color="#ffffff"
              metalness={0.9}
              roughness={0.1}
              opacity={0.6}
              transparent
            />
          </mesh>
        ))}

        {/* Hub outer */}
        <mesh>
          <cylinderGeometry args={[0.2, 0.2, 0.15, 32]} />
          <meshStandardMaterial
            color="#fd79a8"
            metalness={0.8}
            roughness={0.2}
            emissive="#fd79a8"
            emissiveIntensity={0.3}
          />
        </mesh>
      </group>

      {/* Center glow */}
      <mesh ref={innerRef}>
        <sphereGeometry args={[0.15, 32, 32]} />
        <MeshDistortMaterial
          color="#00d4aa"
          emissive="#00d4aa"
          emissiveIntensity={1}
          distort={0.4}
          speed={2}
          transparent
          opacity={0.8}
        />
      </mesh>
    </group>
  )
}

function FloatingParticles() {
  const particlesRef = useRef<THREE.Points>(null)

  const geometry = useMemo(() => {
    const geo = new THREE.BufferGeometry()
    const count = 50
    const positions = new Float32Array(count * 3)
    for (let i = 0; i < count; i++) {
      positions[i * 3] = (Math.random() - 0.5) * 10
      positions[i * 3 + 1] = (Math.random() - 0.5) * 10
      positions[i * 3 + 2] = (Math.random() - 0.5) * 5
    }
    geo.setAttribute('position', new THREE.BufferAttribute(positions, 3))
    return geo
  }, [])

  useFrame((state) => {
    if (particlesRef.current) {
      particlesRef.current.rotation.y = state.clock.elapsedTime * 0.05
      particlesRef.current.rotation.x = Math.sin(state.clock.elapsedTime * 0.1) * 0.1
    }
  })

  return (
    <points ref={particlesRef} geometry={geometry}>
      <pointsMaterial
        size={0.05}
        color="#00d4aa"
        transparent
        opacity={0.6}
        sizeAttenuation
      />
    </points>
  )
}

function GlowingOrb({ position }: { position: [number, number, number] }) {
  const ref = useRef<THREE.Mesh>(null)

  useFrame((state) => {
    if (ref.current) {
      ref.current.position.y = position[1] + Math.sin(state.clock.elapsedTime * 2) * 0.3
    }
  })

  return (
    <Float speed={2} rotationIntensity={0.5} floatIntensity={1}>
      <Trail
        width={1}
        length={6}
        color="#6c5ce7"
        attenuation={(t) => t * t}
      >
        <mesh ref={ref} position={position}>
          <sphereGeometry args={[0.15, 32, 32]} />
          <MeshDistortMaterial
            color="#6c5ce7"
            emissive="#6c5ce7"
            emissiveIntensity={2}
            distort={0.3}
            speed={3}
          />
        </mesh>
      </Trail>
    </Float>
  )
}

function RouteLines() {
  const lineRef = useRef<THREE.Line>(null!)

  const lineObject = useMemo(() => {
    const pts = []
    for (let i = 0; i <= 50; i++) {
      const t = i / 50
      pts.push(
        new THREE.Vector3(
          -4 + t * 8,
          Math.sin(t * Math.PI * 3) * 0.5,
          -2 + Math.cos(t * Math.PI * 2) * 0.5
        )
      )
    }
    const geo = new THREE.BufferGeometry().setFromPoints(pts)
    geo.computeBoundingSphere()
    const mat = new THREE.LineBasicMaterial({
      color: '#00d4aa',
      opacity: 0.5,
      transparent: true
    })
    return new THREE.Line(geo, mat)
  }, [])

  useFrame((state) => {
    if (lineRef.current) {
      lineRef.current.rotation.y = Math.sin(state.clock.elapsedTime * 0.5) * 0.1
    }
  })

  return (
    <primitive ref={lineRef} object={lineObject} />
  )
}

export default function BikeScene() {
  return (
    <div style={{ width: '100%', height: '100%', position: 'absolute', inset: 0 }}>
      <Canvas
        camera={{ position: [0, 0, 6], fov: 50 }}
        gl={{ antialias: true, alpha: true }}
        style={{ background: 'transparent' }}
      >
        <ambientLight intensity={0.3} />
        <pointLight position={[10, 10, 10]} intensity={1} color="#00d4aa" />
        <pointLight position={[-10, -10, -10]} intensity={0.5} color="#6c5ce7" />
        <pointLight position={[0, 5, 0]} intensity={0.3} color="#fd79a8" />

        <Float speed={1.5} rotationIntensity={0.2} floatIntensity={0.5}>
          <BikeWheel position={[0, 0, 0]} scale={1.2} />
        </Float>

        <BikeWheel position={[-3, -1.5, -2]} scale={0.5} />
        <BikeWheel position={[3.5, 1.5, -3]} scale={0.4} />

        <GlowingOrb position={[-2, 2, 1]} />
        <GlowingOrb position={[2.5, -1, 0.5]} />
        <GlowingOrb position={[0, -2, 1]} />

        <RouteLines />
        <FloatingParticles />
      </Canvas>
    </div>
  )
}
