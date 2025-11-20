///
/// Copyright © 2023 ThingsBoard, Inc.
///

import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { SharedModule } from '@shared/public-api';
import { FutureExtendedTrafficLightViewComponent } from './future-traffic-light-view.component';
import { RestSaltModule, TrafficLightModule } from '../public-api';

@NgModule({
  declarations: [
    FutureExtendedTrafficLightViewComponent
  ],
  imports: [
    CommonModule,
    SharedModule,
    TrafficLightModule,
    RestSaltModule
  ],
  exports: [
    FutureExtendedTrafficLightViewComponent
  ]
})
export class FutureExtendedTrafficLightViewComponentModule {
}
