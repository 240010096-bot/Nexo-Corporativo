-- ============================================================
-- 1. ENUMS (Para restricciones de estado y tipo)
-- ============================================================
CREATE TYPE estado_cuenta_enum AS ENUM ('PENDIENTE_ACTIVACION', 'ACTIVO', 'SUSPENDIDO', 'BLOQUEADO');
CREATE TYPE tipo_empleado_enum AS ENUM ('EMPLEADO', 'LIDER', 'ADMIN_RRHH');
CREATE TYPE estado_interaccion_enum AS ENUM ('PENDIENTE', 'MATCH', 'RECHAZADO');
CREATE TYPE tipo_publicacion_enum AS ENUM ('ANUNCIO_EMPRESA', 'POST_EMPLEADO', 'COMUNICADO_OFICIAL');
CREATE TYPE tipo_medio_enum AS ENUM ('IMAGEN', 'VIDEO', 'DOCUMENTO');

-- ============================================================
-- 2. TABLAS DEL SISTEMA
-- ============================================================

-- Tabla 1: CREDENCIALES Y LOGIN (Autenticación e inicio de sesión)
CREATE TABLE usuarios_auth (
    usuario_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    estado estado_cuenta_enum DEFAULT 'PENDIENTE_ACTIVACION' NOT NULL,
    ultimo_inicio_sesion TIMESTAMPTZ,
    intentos_fallidos INT DEFAULT 0 NOT NULL,
    creado_en TIMESTAMPTZ DEFAULT NOW() NOT NULL,
    CONSTRAINT check_email_corporativo CHECK (email ~* '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$'),
    CONSTRAINT check_intentos_fallidos CHECK (intentos_fallidos >= 0)
);

-- Tabla 2: Departamentos de la empresa
CREATE TABLE departamentos (
    departamento_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL UNIQUE,
    codigo_area VARCHAR(10) NOT NULL UNIQUE,
    creado_en TIMESTAMPTZ DEFAULT NOW() NOT NULL,
    CONSTRAINT check_codigo_area CHECK (codigo_area ~ '^[A-Z]{2,5}$')
);

-- Tabla 3: Perfil Institucional del Empleado (Vinculado a Inicio de Sesión)
CREATE TABLE empleados (
    empleado_id UUID PRIMARY KEY REFERENCES usuarios_auth(usuario_id) ON DELETE CASCADE,
    departamento_id BIGINT NOT NULL REFERENCES departamentos(departamento_id) ON DELETE RESTRICT,
    nombre VARCHAR(100) NOT NULL,
    apellido VARCHAR(100) NOT NULL,
    puesto VARCHAR(100) NOT NULL,
    rol tipo_empleado_enum DEFAULT 'EMPLEADO' NOT NULL,
    creado_en TIMESTAMPTZ DEFAULT NOW() NOT NULL
);

-- Tabla 4: Perfil estilo "Tinder" (Para el sistema de Matching)
CREATE TABLE perfiles_matching (
    perfil_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    empleado_id UUID NOT NULL UNIQUE REFERENCES empleados(empleado_id) ON DELETE CASCADE,
    biografia TEXT,
    visibilidad_matching BOOLEAN DEFAULT TRUE NOT NULL,
    max_distancia_interes_km INT DEFAULT 50 NOT NULL,
    actualizado_en TIMESTAMPTZ DEFAULT NOW() NOT NULL,
    CONSTRAINT check_max_distancia CHECK (max_distancia_interes_km BETWEEN 1 AND 500)
);

-- Tabla 5: Catálogo de Intereses / Hobbies corporativos
CREATE TABLE intereses (
    interes_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL UNIQUE,
    categoria VARCHAR(50) NOT NULL,
    creado_en TIMESTAMPTZ DEFAULT NOW() NOT NULL
);

-- Tabla 6: Relación M:N entre Perfiles e Intereses
CREATE TABLE perfil_intereses (
    perfil_id BIGINT NOT NULL REFERENCES perfiles_matching(perfil_id) ON DELETE CASCADE,
    interes_id INT NOT NULL REFERENCES intereses(interes_id) ON DELETE CASCADE,
    nivel_afinidad INT DEFAULT 3 NOT NULL,
    PRIMARY KEY (perfil_id, interes_id),
    CONSTRAINT check_nivel_afinidad CHECK (nivel_afinidad BETWEEN 1 AND 5)
);

-- Tabla 7: Interacciones / Likes estilo "Tinder"
CREATE TABLE interacciones_matching (
    interaccion_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    emisor_id UUID NOT NULL REFERENCES empleados(empleado_id) ON DELETE CASCADE,
    receptor_id UUID NOT NULL REFERENCES empleados(empleado_id) ON DELETE CASCADE,
    es_like BOOLEAN NOT NULL,
    estado estado_interaccion_enum DEFAULT 'PENDIENTE' NOT NULL,
    creado_en TIMESTAMPTZ DEFAULT NOW() NOT NULL,
    CONSTRAINT check_distintos_usuarios CHECK (emisor_id <> receptor_id),
    CONSTRAINT uq_emisor_receptor UNIQUE (emisor_id, receptor_id)
);

-- Tabla 8: Publicaciones estilo "Twitter / Feed Corporativo"
CREATE TABLE publicaciones (
    publicacion_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    autor_id UUID NOT NULL REFERENCES empleados(empleado_id) ON DELETE CASCADE,
    tipo_publicacion tipo_publicacion_enum DEFAULT 'POST_EMPLEADO' NOT NULL,
    contenido TEXT NOT NULL,
    es_oficial BOOLEAN DEFAULT FALSE NOT NULL,
    creado_en TIMESTAMPTZ DEFAULT NOW() NOT NULL,
    CONSTRAINT check_longitud_contenido CHECK (char_length(contenido) BETWEEN 1 AND 280)
);

-- Tabla 9: Archivos Multimedia adjuntos a las Publicaciones (Imágenes/Videos)
CREATE TABLE publicaciones_media (
    media_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    publicacion_id BIGINT NOT NULL REFERENCES publicaciones(publicacion_id) ON DELETE CASCADE,
    url_archivo TEXT NOT NULL,
    tipo_medio tipo_medio_enum NOT NULL,
    orden INT DEFAULT 1 NOT NULL,
    creado_en TIMESTAMPTZ DEFAULT NOW() NOT NULL,
    CONSTRAINT check_orden_positivo CHECK (orden > 0)
);

-- Tabla 10: Salas de Chat (Se crean automáticamente tras hacer Match)
CREATE TABLE salas_chat (
    sala_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    interaccion_id BIGINT UNIQUE REFERENCES interacciones_matching(interaccion_id) ON DELETE SET NULL,
    es_grupo BOOLEAN DEFAULT FALSE NOT NULL,
    nombre_grupo VARCHAR(100),
    creado_en TIMESTAMPTZ DEFAULT NOW() NOT NULL
);

-- Tabla 11: Mensajes en Directo / Chat
CREATE TABLE mensajes (
    mensaje_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    sala_id BIGINT NOT NULL REFERENCES salas_chat(sala_id) ON DELETE CASCADE,
    emisor_id UUID NOT NULL REFERENCES empleados(empleado_id) ON DELETE CASCADE,
    contenido TEXT NOT NULL,
    leido BOOLEAN DEFAULT FALSE NOT NULL,
    enviado_en TIMESTAMPTZ DEFAULT NOW() NOT NULL,
    CONSTRAINT check_mensaje_no_vacio CHECK (char_length(trim(contenido)) > 0)
);
