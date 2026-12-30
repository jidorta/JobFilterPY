import {Component, signal} from '@angular/core'

interface Oferta{
  nombre: string;
  descripcion: string;
  modalidad: string;
  empresa?: string;
  ubicacion_admitida?: string;
  enlace?: string;
  fuente?: string;
  clasificacion_ia?: 'backend_java' | 'otro_perfil' | 'dudosa';
  motivo_ia?:string;
}

interface Busqueda{
  total:number;
  ofertas:Oferta[];
}

interface EvaluacionJobicy{
  total: number;
  etiquetas: string[];
  matriz:number[][];
  coincidencias: number;
  backend_java_omitidas: number;
  desacuerdos: {
    enlace: string;
    nombre: string;
    etiqueta_manual: string;
    etiqueta_gemini: string;
  }[];
}

@Component({
  selector: 'app-root',
  templateUrl: './app.html',
  styleUrl: './app.css',
})

export class App{
  readonly resultado = signal<Busqueda | null>(null);
  readonly cargando = signal(false);
  readonly error = signal('');
  readonly evaluacion = signal<EvaluacionJobicy | null>(null);
  readonly cargandoEvaluacion = signal(false);
  readonly errorEvaluacion = signal('');

  readonly clasificandoJobicy = signal(false);
  readonly mensajeClasificacionJobicy = signal(' ');

  async clasificarJobicy(): Promise<void>{
    this.clasificandoJobicy.set(true);
    this.mensajeClasificacionJobicy.set('');

    try {
      const respuesta = await fetch('/clasificaciones/jobicy/?max_nuevas=0',{
        method: 'POST',
      });

      if (respuesta.status == 409){
        this.mensajeClasificacionJobicy.set('Ya hay una clasificación en curso.');
        return;
      }

      if (!respuesta.ok){
        this.mensajeClasificacionJobicy.set('No se pudo consultar la clasificación de Jobicy.');
        return;
      }

      const resumen: {
        reutilizadas: number;
        llamadas_gemini: number;
        pendientes: number;
      } = await respuesta.json();

      this.mensajeClasificacionJobicy.set(
        `${resumen.reutilizadas} reutilizadas · ` +
        `${resumen.llamadas_gemini} llamadas a Gemini · ` +
        `${resumen.pendientes} pendientes`,
      );
    }catch{
      this.mensajeClasificacionJobicy.set('No se pudo obtener el resumen de Jobicy.');
    }finally{
      this.clasificandoJobicy.set(false);
    }
  }

  async cargarEvaluacion(): Promise<void>{
    this.evaluacion.set(null);
    this.errorEvaluacion.set('');
    this.cargandoEvaluacion.set(true);

    try{
      const respuesta = await fetch('/evaluacion/jobicy');

      if (!respuesta.ok){
        this.errorEvaluacion.set(
          respuesta.status == 404
          ? 'Primero genera la evaluación con python -m script.etiquetar_jobicy'
          : 'No se pudo cargar la evaluación de Jobicy',
        );
        return;
      }


      const datos: EvaluacionJobicy = await respuesta.json();
      this.evaluacion.set(datos);
    }catch(error){
      console.error('Error al cargar la evaluación de Jobicy: ' , error);
      this.errorEvaluacion.set('No se pudo cargar la evaluación de Jobicy.');
    }finally{
      this.cargandoEvaluacion.set(false);
    }
  }
  async buscar(
    palabra: string,
    modalidad:string,
    fuente = 'csv',
    excluirNoCompatibles = false,
    soloBackendJava = false,
  ):Promise<void>{
    const filtros = new URLSearchParams();
    filtros.set('fuente',fuente)

    if(excluirNoCompatibles){
      filtros.set('excluir_no_compatibles', 'true');
    }

    if(palabra.trim()){
      filtros.set('palabra', palabra.trim());
    }

    if(modalidad){
      filtros.set('modalidad', modalidad);
    }

    this.resultado.set(null);
    this.error.set('');
    this.cargando.set(true);

    try{
      if (fuente == 'jobicy' && soloBackendJava){
        filtros.set('clasificacion_ia', 'backend_java');
      }

      const respuesta = await fetch(`/ofertas?${filtros}`);

      if (!respuesta.ok){
        throw new Error (`HTTP ${respuesta.status}`);
      }

      const datos: Busqueda = await respuesta.json();
      this.resultado.set(datos);
    }catch{
      this.error.set('No se pudieron cargar las ofertas. Comprueba que FastAPI esté en marcha.');
    }finally{
      this.cargando.set(false);
    }
  }
}
