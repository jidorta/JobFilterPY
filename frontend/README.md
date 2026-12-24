# JobfilterWeb

This project was generated using [Angular CLI](https://github.com/angular/angular-cli) version 22.3.2.

## Development server

To start a local development server, run:

```bash
ng serve
```

Once the server is running, open your browser and navigate to `http://localhost:4200/`. The application will automatically reload whenever you modify any of the source files.

## Code scaffolding

Angular CLI includes powerful code scaffolding tools. To generate a new component, run:

```bash
ng generate component component-name
```

For a complete list of available schematics (such as `components`, `directives`, or `pipes`), run:

```bash
ng generate --help
```

## Building

To build the project run:

```bash
ng build
```

This will compile your project and store the build artifacts in the `dist/` directory. By default, the production build optimizes your application for performance and speed.

## Running unit tests

To execute unit tests with the [Vitest](https://vitest.dev/) test runner, use the following command:

```bash
ng test
```

## Running end-to-end tests

For end-to-end (e2e) testing, run:

```bash
ng e2e
```
## Ejecutar JobFilterPY en local

1. Desde la raíz del repositorio, instala las dependencias de Python y arranca FastAPI:

   ```powershell
   python -m pip install -r requirements.txt
   python -m uvicorn script.api:app --reload
   ```

2. En otra terminal, desde la raíz del repositorio, entra en `frontend` y arranca Angular:

   ```powershell
   cd frontend
   npm.cmd ci
   npm.cmd start -- --proxy-config src/proxy.conf.json
   ```

3. Abre [http://localhost:4200](http://localhost:4200). Con los datos de ejemplo,
   busca `Java` y selecciona **Remoto** para ver la oferta «Programador Java».
   
Angular CLI does not come with an end-to-end testing framework by default. You can choose one that suits your needs.

## Additional Resources

For more information on using the Angular CLI, including detailed command references, visit the [Angular CLI Overview and Command Reference](https://angular.dev/tools/cli) page.
