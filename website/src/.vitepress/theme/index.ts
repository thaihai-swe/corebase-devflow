import FlowDiagram from './components/FlowDiagram.vue';
import DefaultTheme from 'vitepress/theme';
import WorkflowSimulator from './components/WorkflowSimulator.vue';
import SkillCatalog from './components/SkillCatalog.vue';
import DiagramGallery from './components/DiagramGallery.vue';
import AuthorCard from './components/AuthorCard.vue';
import './custom.css';

export default {
  extends: DefaultTheme,
  enhanceApp({ app }) {
    app.component('FlowDiagram', FlowDiagram);
    app.component('WorkflowSimulator', WorkflowSimulator);
    app.component('SkillCatalog', SkillCatalog);
    app.component('DiagramGallery', DiagramGallery);
    app.component('AuthorCard', AuthorCard);
  },
};
