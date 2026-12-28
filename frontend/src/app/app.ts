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

@Component({
  selector: 'app-root',
  templateUrl: './app.html',
  styleUrl: './app.css',
})

export class App{
  readonly resultado = signal<Busqueda | null>(null);
  readonly cargando = signal(false);
  readonly error = signal('');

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
