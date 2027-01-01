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

type EtiquetaJobicy = 'backend_java' | 'otro_perfil' | 'dudosa';

interface OfertaPendienteJobicy{
  enlace: string;
  nombre: string;
  descripcion: string;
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

  readonly ofertaPendiente = signal<OfertaPendienteJobicy | null>(null);
  readonly revisandoOferta = signal(false);
  readonly mensajeRevision = signal('');

  async clasificarJobicy(): Promise<void>{
    this.clasificandoJobicy.set(true);
    this.mensajeClasificacionJobicy.set('');

    try {
      const respuesta = await fetch('/clasificaciones/jobicy/?max_nuevas=1',{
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


  async cargarOfertaPendiente():Promise<void>{
    this.revisandoOferta.set(true);
    this.mensajeRevision.set('');
    this.ofertaPendiente.set(null);


    try{
      const respuesta = await fetch('/evaluacion/jobicy/pendiente');
      if (!respuesta.ok){
        this.mensajeRevision.set('No se pudo cargar la oferta pendiente.');
        return;
      }

      const datos : {oferta: OfertaPendienteJobicy | null} = await respuesta.json();
      this.ofertaPendiente.set(datos.oferta);

      if(datos.oferta == null){
        this.mensajeClasificacionJobicy.set('No hay ofertas pendientes de revisión.');
      }

    }catch{
      this.mensajeRevision.set('No se pudo conectar con FastAPI.');
    }finally{
      this.revisandoOferta.set(false);
    }
  }

  async guardarEtiquetaManual(etiqueta: EtiquetaJobicy):Promise<void>{
    const oferta = this.ofertaPendiente();
    if (oferta == null){
      return;
    }

    this.revisandoOferta.set(true);
    this.mensajeRevision.set('');

    try{
      const respuesta = await fetch('/evaluacion/jobicy/etiquetas',{
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
        enlace: oferta.enlace,
        etiqueta_manual: etiqueta,
      }),
    });

    if(respuesta.status == 400){
      this.ofertaPendiente.set(null);
      this.mensajeRevision.set('La oferta ya fue revisada. Puedes cargar la siguiente.');
      return;
    }

    if (!respuesta.ok){
      this.mensajeRevision.set('No se pudo guardar tu etiqueta.');
      return;
    }

    const registro: {etiqueta_gemini: EtiquetaJobicy} = await respuesta.json()
    this.ofertaPendiente.set(null);
    this.mensajeRevision.set( `Etiqueta guardada. Gemini eligió ${registro.etiqueta_gemini}.`,);
    await this.cargarEvaluacion()
  } catch {
    this.mensajeRevision.set('No se pudo conectar con FastAPI.');
  } finally {
    this.revisandoOferta.set(false);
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
