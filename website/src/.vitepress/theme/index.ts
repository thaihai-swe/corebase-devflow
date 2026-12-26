import { defineAsyncComponent } from 'vue';
import DefaultTheme from 'vitepress/theme';
import WorkflowSimulator from './components/WorkflowSimulator.vue';
import SkillCatalog from './components/SkillCatalog.vue';
import AuthorCard from './components/AuthorCard.vue';
import './custom.css';

export default {
  extends: DefaultTheme,
  enhanceApp({ app }) {
    app.component('FlowDiagram', defineAsyncComponent(() => import('./components/FlowDiagram.vue')));
    app.component('WorkflowSimulator', WorkflowSimulator);
    app.component('SkillCatalog', SkillCatalog);
    app.component('DiagramGallery', defineAsyncComponent(() => import('./components/DiagramGallery.vue')));
    app.component('AuthorCard', AuthorCard);
  },
};
