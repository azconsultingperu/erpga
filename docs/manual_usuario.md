# Manual de Usuario: EduCore ERP (Panel)

## Acceso
1. Abrir `login.html`.
2. Ingresar usuario, contraseña e institución (subdominio). Demo: `admin` / `Admin123!` / `demo`.
3. Al entrar verá el Panel con KPIs y gráficos.

## Navegación
- **Menú lateral**: módulos agrupados (Académico, Operaciones, Sistema). Colapsable.
- **Buscador global** en la barra superior.
- **Modo claro/oscuro**: botón de luna/sol.
- **Notificaciones** y **perfil** a la derecha.

## Gestión de usuarios y roles
- `Usuarios` (Personas): crear, editar, asignar roles.
- `Seguridad` → Roles y Permisos: definir acceso fino por módulo.

## Seguridad de la cuenta (vista Seguridad)
- **Autenticación en dos pasos (2FA)**: Configurar → escanear el código con una
  app TOTP (Google Authenticator, etc.) → confirmar con un código de 6 dígitos.
  Una vez activo, el login exige el segundo paso.
- **Sesiones activas**: se listan con fecha, IP y dispositivo. "Revocar" cierra
  una sesión concreta; "Cerrar otras sesiones" revoca todas salvo la del
  navegador actual. Útil si sospechas acceso desde otro equipo.
- **Registro de auditoría**: la vista Seguridad incluye una tabla con los
  eventos de seguridad y los cambios de datos (quién, qué, cuándo y desde qué
  IP). Puedes filtrar por texto, acción, entidad y rango de fechas, navegar por
  páginas y exportar el resultado a CSV o JSON.

## Recuperar contraseña
1. En el login, pulsa "¿Olvidaste tu contraseña?".
2. Ingresa tu correo institucional y la institución.
3. Llega un código de recuperación por correo (en el entorno demo el código se
   muestra directamente en el formulario).
4. Ingresa el código y una nueva contraseña (mínimo 8 caracteres).
5. Al confirmar, la contraseña cambia y se cierran todas las sesiones activas.

## Buenas prácticas
- Cierra sesión en equipos compartidos.
- Revisa la auditoría para trazabilidad.
- Usa contraseñas robustas; activa 2FA cuando esté disponible.
- Si pierdes un dispositivo, "Cerrar otras sesiones" te protege mientras
  regeneras el secreto de 2FA.

## Notas de la Fase 1
Los módulos Académico, Matrículas, Tesorería, etc. aparecen como
"placeholder" preparados para conectarse a su API correspondiente en fases
siguientes. La base de seguridad, multi-tenant y la interfaz ya están operativas.
